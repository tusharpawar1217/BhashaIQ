"""Text chunking strategies for embedding generation."""

import hashlib
import re
from dataclasses import dataclass
from typing import List

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class TextChunk:
    """A single text chunk with metadata."""
    text: str
    chunk_index: int
    start_char: int
    end_char: int
    word_count: int
    text_hash: str


class TextChunker:
    """Chunk text into overlapping segments for retrieval."""

    def __init__(self):
        """Initialize chunker with settings."""
        settings = get_settings()
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
        logger.info(
            "chunker_initialized",
            chunk_size=self.chunk_size,
            overlap=self.chunk_overlap
        )

    def chunk_text(self, text: str) -> List[TextChunk]:
        """Chunk text with overlap.
        
        Args:
            text: Full document text
            
        Returns:
            List of text chunks
        """
        logger.info("chunking_text", text_length=len(text))
        
        # Clean and normalize text
        text = self._normalize_text(text)
        
        # Split into sentences first (better semantic boundaries)
        sentences = self._split_sentences(text)
        
        # Group sentences into chunks
        chunks = self._create_chunks(sentences, text)
        
        logger.info("chunking_complete", chunk_count=len(chunks))
        return chunks

    def _normalize_text(self, text: str) -> str:
        """Normalize text for chunking.
        
        Args:
            text: Raw text
            
        Returns:
            Normalized text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers (common in PDFs)
        text = re.sub(r'\n\d+\n', '\n', text)
        
        return text.strip()

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences respecting multiple languages.
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting for Devanagari and Latin scripts
        # Devanagari full stop: । (U+0964)
        # English full stop: .
        
        # Split on sentence terminators
        sentence_pattern = r'[।\.!?]\s+'
        sentences = re.split(sentence_pattern, text)
        
        # Remove empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences

    def _create_chunks(self, sentences: List[str], full_text: str) -> List[TextChunk]:
        """Create overlapping chunks from sentences.
        
        Args:
            sentences: List of sentences
            full_text: Original full text for position tracking
            
        Returns:
            List of TextChunk objects
        """
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # Check if adding this sentence exceeds chunk size
            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Create chunk from accumulated sentences
                chunk_text = " ".join(current_chunk)
                chunk = self._create_chunk_object(
                    chunk_text, chunk_index, full_text
                )
                chunks.append(chunk)
                chunk_index += 1
                
                # Start new chunk with overlap
                # Keep last N characters for overlap
                overlap_text = chunk_text[-self.chunk_overlap:]
                overlap_sentences = [s for s in current_chunk if s in overlap_text]
                
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk = self._create_chunk_object(
                chunk_text, chunk_index, full_text
            )
            chunks.append(chunk)
        
        return chunks

    def _create_chunk_object(
        self, text: str, chunk_index: int, full_text: str
    ) -> TextChunk:
        """Create TextChunk object with metadata.
        
        Args:
            text: Chunk text
            chunk_index: Index of chunk
            full_text: Full document text
            
        Returns:
            TextChunk object
        """
        # Find position in full text (approximate)
        start_char = full_text.find(text[:100]) if len(text) >= 100 else full_text.find(text)
        end_char = start_char + len(text) if start_char != -1 else len(text)
        
        # Calculate hash
        text_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()
        
        # Count words
        word_count = len(text.split())
        
        return TextChunk(
            text=text,
            chunk_index=chunk_index,
            start_char=max(0, start_char),
            end_char=end_char,
            word_count=word_count,
            text_hash=text_hash
        )
