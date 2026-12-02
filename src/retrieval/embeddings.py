"""Multilingual embedding generation."""

from functools import lru_cache
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class EmbeddingModel:
    """Wrapper for multilingual embedding model."""

    def __init__(self):
        """Initialize embedding model."""
        settings = get_settings()
        self.model_name = settings.embedding_model
        self.dimension = settings.embedding_dimension
        self._model: SentenceTransformer | None = None
        logger.info("embedding_model_initialized", model=self.model_name)

    @property
    def model(self) -> SentenceTransformer:
        """Lazy load model on first use."""
        if self._model is None:
            logger.info("loading_embedding_model", model=self.model_name)
            self._model = SentenceTransformer(self.model_name)
            logger.info("embedding_model_loaded")
        return self._model

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for single text.
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector as list
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate embeddings for multiple texts.
        
        Args:
            texts: List of input texts
            batch_size: Batch size for encoding
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 100
        )
        return embeddings.tolist()

    def add_prefix_for_retrieval(self, text: str, is_query: bool = False) -> str:
        """Add task-specific prefix for E5 models.
        
        E5 models benefit from task prefixes:
        - "query: " for search queries
        - "passage: " for documents
        
        Args:
            text: Input text
            is_query: Whether this is a query (vs document passage)
            
        Returns:
            Prefixed text
        """
        if "e5" in self.model_name.lower():
            prefix = "query: " if is_query else "passage: "
            return f"{prefix}{text}"
        return text


@lru_cache(maxsize=1)
def get_embedding_model() -> EmbeddingModel:
    """Get cached embedding model instance."""
    return EmbeddingModel()
