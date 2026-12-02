"""Text extraction from various document formats."""

import io
from dataclasses import dataclass
from typing import Optional

from pypdf import PdfReader

from src.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ExtractionResult:
    """Result of text extraction."""
    text: str
    page_count: int
    word_count: int
    extraction_method: str
    confidence: float
    metadata: dict


class DocumentExtractor:
    """Extract text from PDF and TXT files."""

    def extract(self, file_content: bytes, filename: str) -> ExtractionResult:
        """Extract text from document.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            
        Returns:
            Extraction result with text and metadata
        """
        if filename.endswith('.pdf'):
            return self._extract_pdf(file_content)
        elif filename.endswith('.txt'):
            return self._extract_txt(file_content)
        else:
            raise ValueError(f"Unsupported file type: {filename}")

    def _extract_pdf(self, file_content: bytes) -> ExtractionResult:
        """Extract text from PDF.
        
        Args:
            file_content: PDF file bytes
            
        Returns:
            Extraction result
        """
        logger.info("extracting_pdf")
        
        try:
            # Read PDF
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)
            
            # Extract text from all pages
            text_parts = []
            page_count = len(reader.pages)
            
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            
            full_text = "\n\n".join(text_parts)
            word_count = len(full_text.split())
            
            # Calculate confidence based on extraction quality
            confidence = self._estimate_pdf_confidence(full_text, page_count)
            
            # Extract metadata
            metadata = {}
            if reader.metadata:
                metadata = {
                    "title": reader.metadata.get("/Title"),
                    "author": reader.metadata.get("/Author"),
                    "creation_date": reader.metadata.get("/CreationDate"),
                }
            
            logger.info(
                "pdf_extracted",
                pages=page_count,
                words=word_count,
                confidence=confidence
            )
            
            return ExtractionResult(
                text=full_text,
                page_count=page_count,
                word_count=word_count,
                extraction_method="pypdf",
                confidence=confidence,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error("pdf_extraction_failed", error=str(e))
            raise

    def _extract_txt(self, file_content: bytes) -> ExtractionResult:
        """Extract text from TXT file.
        
        Args:
            file_content: TXT file bytes
            
        Returns:
            Extraction result
        """
        logger.info("extracting_txt")
        
        # Try UTF-8 first, fallback to latin-1
        try:
            text = file_content.decode('utf-8')
        except UnicodeDecodeError:
            text = file_content.decode('latin-1', errors='ignore')
        
        word_count = len(text.split())
        
        return ExtractionResult(
            text=text,
            page_count=1,
            word_count=word_count,
            extraction_method="text",
            confidence=1.0,
            metadata={}
        )

    def _estimate_pdf_confidence(self, text: str, page_count: int) -> float:
        """Estimate extraction quality confidence.
        
        Args:
            text: Extracted text
            page_count: Number of pages
            
        Returns:
            Confidence score (0-1)
        """
        if not text or len(text.strip()) < 50:
            return 0.1  # Very little text extracted
        
        # Calculate average words per page
        words = text.split()
        avg_words_per_page = len(words) / page_count if page_count > 0 else 0
        
        # Heuristic: typical document has 200-500 words per page
        if avg_words_per_page > 100:
            confidence = 0.9
        elif avg_words_per_page > 50:
            confidence = 0.7
        elif avg_words_per_page > 20:
            confidence = 0.5
        else:
            confidence = 0.3  # Likely scanned PDF or extraction issues
        
        return confidence
