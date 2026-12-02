"""Complete document ingestion pipeline."""

import hashlib
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.database.models import Document, DocumentChunk
from src.ingestion.chunker import TextChunker
from src.ingestion.extractors import DocumentExtractor
from src.language.detector import Language, LanguageDetector
from src.retrieval.embeddings import get_embedding_model

logger = get_logger(__name__)


class DocumentIngestionPipeline:
    """Complete pipeline for processing and indexing documents."""

    def __init__(self, db: Session):
        """Initialize pipeline components.
        
        Args:
            db: Database session
        """
        self.db = db
        self.extractor = DocumentExtractor()
        self.chunker = TextChunker()
        self.language_detector = LanguageDetector()
        self.embedding_model = get_embedding_model()
        
        logger.info("ingestion_pipeline_initialized")

    def ingest_document(
        self,
        file_content: bytes,
        filename: str,
        title: Optional[str] = None,
        source_url: Optional[str] = None,
        source_type: str = "policy_document",
        language_hint: Optional[Language] = None,
        department: Optional[str] = None,
        published_date: Optional[datetime] = None,
    ) -> int:
        """Process and index a document.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            title: Document title
            source_url: Source URL
            source_type: Type of document
            language_hint: Optional language hint
            department: Issuing department
            published_date: Publication date
            
        Returns:
            Document ID
        """
        logger.info("ingesting_document", filename=filename)
        
        # Step 1: Calculate content hash (for deduplication)
        content_hash = hashlib.sha256(file_content).hexdigest()
        
        # Check if document already exists
        existing_doc = (
            self.db.query(Document)
            .filter(Document.content_hash == content_hash)
            .first()
        )
        
        if existing_doc:
            logger.info("document_already_exists", document_id=existing_doc.id)
            return existing_doc.id
        
        # Step 2: Extract text
        extraction_result = self.extractor.extract(file_content, filename)
        
        if not extraction_result.text or len(extraction_result.text.strip()) < 50:
            raise ValueError("Extracted text is too short or empty")
        
        # Step 3: Detect language
        language_result = self.language_detector.detect(
            extraction_result.text[:5000],  # Use first 5000 chars
            hint=language_hint
        )
        
        # Step 4: Chunk text
        chunks = self.chunker.chunk_text(extraction_result.text)
        
        if not chunks:
            raise ValueError("No chunks created from document")
        
        # Step 5: Create document record
        document = Document(
            title=title or filename,
            content_hash=content_hash,
            source_url=source_url,
            source_type=source_type,
            language=language_result.language.value,
            language_confidence=language_result.confidence,
            script=language_result.script.value,
            published_date=published_date,
            retrieved_date=datetime.utcnow(),
            department=department,
            extraction_method=extraction_result.extraction_method,
            extraction_confidence=extraction_result.confidence,
            page_count=extraction_result.page_count,
            word_count=extraction_result.word_count,
            file_size_bytes=len(file_content),
            mime_type=self._get_mime_type(filename),
            metadata_json=extraction_result.metadata,
        )
        
        self.db.add(document)
        self.db.flush()  # Get document ID
        
        logger.info(
            "document_created",
            document_id=document.id,
            language=language_result.language.value,
            chunks=len(chunks)
        )
        
        # Step 6: Generate embeddings and create chunk records
        self._process_chunks(document, chunks, language_result.language)
        
        self.db.commit()
        
        logger.info(
            "document_ingested_successfully",
            document_id=document.id,
            chunk_count=len(chunks)
        )
        
        return document.id

    def _process_chunks(
        self, document: Document, chunks: list, language: Language
    ):
        """Process chunks: generate embeddings and store.
        
        Args:
            document: Document record
            chunks: List of TextChunk objects
            language: Detected language
        """
        logger.info("processing_chunks", count=len(chunks))
        
        # Prepare texts for batch embedding
        chunk_texts = [chunk.text for chunk in chunks]
        
        # Add E5 prefix for documents
        prefixed_texts = [
            self.embedding_model.add_prefix_for_retrieval(text, is_query=False)
            for text in chunk_texts
        ]
        
        # Generate embeddings in batch
        embeddings = self.embedding_model.embed_batch(prefixed_texts)
        
        # Create chunk records
        for chunk, embedding in zip(chunks, embeddings):
            doc_chunk = DocumentChunk(
                document_id=document.id,
                text=chunk.text,
                text_hash=chunk.text_hash,
                chunk_index=chunk.chunk_index,
                start_char=chunk.start_char,
                end_char=chunk.end_char,
                language=language.value,
                embedding=embedding,
                word_count=chunk.word_count,
            )
            self.db.add(doc_chunk)
        
        logger.info("chunks_processed", count=len(chunks))

    def _get_mime_type(self, filename: str) -> str:
        """Get MIME type from filename.
        
        Args:
            filename: File name
            
        Returns:
            MIME type string
        """
        if filename.endswith('.pdf'):
            return 'application/pdf'
        elif filename.endswith('.txt'):
            return 'text/plain'
        else:
            return 'application/octet-stream'
