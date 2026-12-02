"""Hybrid retrieval combining BM25 and dense vector search."""

from collections import defaultdict
from typing import List, Tuple

from rank_bm25 import BM25Okapi
from sqlalchemy import func
from sqlalchemy.orm import Session

from src.agents.state import RetrievedChunk
from src.core.config import get_settings
from src.core.logging import get_logger
from src.database.models import Document, DocumentChunk
from src.language.detector import Language
from src.retrieval.embeddings import get_embedding_model

logger = get_logger(__name__)


class HybridRetriever:
    """Hybrid retrieval using BM25 + dense vector search with RRF fusion."""

    def __init__(self, db: Session):
        """Initialize hybrid retriever.
        
        Args:
            db: Database session
        """
        self.db = db
        self.settings = get_settings()
        self.embedding_model = get_embedding_model()

        # BM25 indexes per language (lazy loaded)
        self._bm25_indexes: dict[Language, BM25Okapi] = {}
        self._chunk_id_maps: dict[Language, List[int]] = {}

    def retrieve(
        self,
        query: str,
        language: Language,
        top_k: int = None,
        filters: dict = None
    ) -> List[RetrievedChunk]:
        """Perform hybrid retrieval with RRF fusion.
        
        Args:
            query: Search query
            language: Query language
            top_k: Number of results (default from settings)
            filters: Optional metadata filters
            
        Returns:
            List of retrieved chunks with scores
        """
        if top_k is None:
            top_k = self.settings.top_k_retrieval

        logger.info("hybrid_retrieval_started", language=language.value, top_k=top_k)

        # Get candidates from both methods
        bm25_results = self._bm25_search(query, language, top_k * 2)
        dense_results = self._dense_search(query, language, top_k * 2, filters)

        # Reciprocal Rank Fusion
        fused_results = self._reciprocal_rank_fusion(
            bm25_results, dense_results, top_k
        )

        # Fetch full chunk data
        chunks = self._fetch_chunks(fused_results)

        logger.info("hybrid_retrieval_completed", retrieved_count=len(chunks))
        return chunks

    def _bm25_search(
        self, query: str, language: Language, top_k: int
    ) -> List[Tuple[int, float]]:
        """BM25 lexical search.
        
        Args:
            query: Search query
            language: Target language
            top_k: Number of results
            
        Returns:
            List of (chunk_id, score) tuples
        """
        # Build or retrieve BM25 index for language
        if language not in self._bm25_indexes:
            self._build_bm25_index(language)

        bm25 = self._bm25_indexes.get(language)
        if not bm25:
            logger.warning("bm25_index_not_found", language=language.value)
            return []

        # Tokenize query (simple whitespace split)
        query_tokens = query.lower().split()

        # Get BM25 scores
        scores = bm25.get_scores(query_tokens)

        # Get top-k results
        chunk_ids = self._chunk_id_maps[language]
        top_indices = scores.argsort()[-top_k:][::-1]

        results = [
            (chunk_ids[idx], float(scores[idx]))
            for idx in top_indices
            if scores[idx] > 0
        ]

        return results

    def _dense_search(
        self,
        query: str,
        language: Language,
        top_k: int,
        filters: dict = None
    ) -> List[Tuple[int, float]]:
        """Dense vector similarity search using pgvector.
        
        Args:
            query: Search query
            language: Target language
            top_k: Number of results
            filters: Optional metadata filters
            
        Returns:
            List of (chunk_id, score) tuples
        """
        # Generate query embedding
        query_with_prefix = self.embedding_model.add_prefix_for_retrieval(
            query, is_query=True
        )
        query_embedding = self.embedding_model.embed_text(query_with_prefix)

        # Build base query
        query_obj = (
            self.db.query(
                DocumentChunk.id,
                DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")
            )
            .filter(DocumentChunk.embedding.isnot(None))
            .filter(DocumentChunk.language == language.value)
        )

        # Apply filters (e.g., date range, department)
        if filters:
            query_obj = self._apply_filters(query_obj, filters)

        # Get top-k by similarity
        results = query_obj.order_by("distance").limit(top_k).all()

        # Convert distance to similarity score (1 - cosine_distance)
        return [(chunk_id, 1.0 - distance) for chunk_id, distance in results]

    def _reciprocal_rank_fusion(
        self,
        bm25_results: List[Tuple[int, float]],
        dense_results: List[Tuple[int, float]],
        top_k: int,
        k: int = 60
    ) -> List[Tuple[int, float]]:
        """Reciprocal Rank Fusion to combine rankings.
        
        RRF formula: score(d) = Σ 1 / (k + rank(d))
        
        Args:
            bm25_results: BM25 (chunk_id, score) tuples
            dense_results: Dense (chunk_id, score) tuples
            top_k: Number of final results
            k: RRF constant (typically 60)
            
        Returns:
            Fused and sorted (chunk_id, score) tuples
        """
        rrf_scores = defaultdict(float)

        # Add BM25 ranks
        for rank, (chunk_id, _) in enumerate(bm25_results, start=1):
            rrf_scores[chunk_id] += 1.0 / (k + rank)

        # Add dense ranks
        for rank, (chunk_id, _) in enumerate(dense_results, start=1):
            rrf_scores[chunk_id] += 1.0 / (k + rank)

        # Sort by RRF score
        fused = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)

        return fused[:top_k]

    def _build_bm25_index(self, language: Language):
        """Build BM25 index for a language.
        
        Args:
            language: Language to index
        """
        logger.info("building_bm25_index", language=language.value)

        # Fetch all chunks for language
        chunks = (
            self.db.query(DocumentChunk.id, DocumentChunk.text)
            .filter(DocumentChunk.language == language.value)
            .all()
        )

        if not chunks:
            logger.warning("no_chunks_for_language", language=language.value)
            return

        # Tokenize documents
        chunk_ids = [chunk_id for chunk_id, _ in chunks]
        tokenized_docs = [text.lower().split() for _, text in chunks]

        # Build BM25 index
        bm25 = BM25Okapi(tokenized_docs)

        # Cache index
        self._bm25_indexes[language] = bm25
        self._chunk_id_maps[language] = chunk_ids

        logger.info("bm25_index_built", language=language.value, doc_count=len(chunks))

    def _apply_filters(self, query_obj, filters: dict):
        """Apply metadata filters to query.
        
        Args:
            query_obj: SQLAlchemy query
            filters: Filter dictionary
            
        Returns:
            Modified query
        """
        # Join with Document table for metadata filtering
        query_obj = query_obj.join(Document, DocumentChunk.document_id == Document.id)

        if "date_from" in filters:
            query_obj = query_obj.filter(Document.published_date >= filters["date_from"])

        if "date_to" in filters:
            query_obj = query_obj.filter(Document.published_date <= filters["date_to"])

        if "department" in filters:
            query_obj = query_obj.filter(Document.department == filters["department"])

        if "source_type" in filters:
            query_obj = query_obj.filter(Document.source_type == filters["source_type"])

        return query_obj

    def _fetch_chunks(
        self, chunk_scores: List[Tuple[int, float]]
    ) -> List[RetrievedChunk]:
        """Fetch full chunk data from database.
        
        Args:
            chunk_scores: List of (chunk_id, score) tuples
            
        Returns:
            List of RetrievedChunk objects
        """
        chunk_ids = [chunk_id for chunk_id, _ in chunk_scores]
        score_map = dict(chunk_scores)

        chunks = (
            self.db.query(DocumentChunk, Document)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(DocumentChunk.id.in_(chunk_ids))
            .all()
        )

        # Convert to RetrievedChunk objects
        retrieved_chunks = []
        for chunk, doc in chunks:
            retrieved_chunks.append(
                RetrievedChunk(
                    chunk_id=chunk.id,
                    document_id=doc.id,
                    text=chunk.text,
                    score=score_map[chunk.id],
                    language=Language(chunk.language),
                    page_number=chunk.page_number,
                    source_url=doc.source_url,
                    document_title=doc.title,
                    metadata={
                        "published_date": doc.published_date.isoformat() if doc.published_date else None,
                        "department": doc.department,
                        "source_type": doc.source_type,
                    }
                )
            )

        # Sort by score
        retrieved_chunks.sort(key=lambda x: x.score, reverse=True)

        return retrieved_chunks

    def refresh_bm25_index(self, language: Language):
        """Refresh BM25 index for a language.
        
        Args:
            language: Language to refresh
        """
        if language in self._bm25_indexes:
            del self._bm25_indexes[language]
            del self._chunk_id_maps[language]

        self._build_bm25_index(language)
