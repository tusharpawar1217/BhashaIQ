"""API request and response schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from src.agents.state import AnswerStatus
from src.language.detector import Language, Script


class QueryRequest(BaseModel):
    """Query request schema."""
    
    query: str = Field(..., description="User query", min_length=1, max_length=1000)
    session_id: str = Field(..., description="Session identifier")
    user_id: Optional[str] = Field(None, description="Optional user identifier")
    language_hint: Optional[Language] = Field(None, description="Optional language hint")


class CitationResponse(BaseModel):
    """Citation in response."""
    
    document_id: int
    document_title: str
    source_url: Optional[str]
    page_number: Optional[int]
    excerpt: str
    relevance_score: float


class QueryResponse(BaseModel):
    """Query response schema."""
    
    answer: str
    status: AnswerStatus
    confidence: float
    
    detected_language: Language
    script: Script
    language_confidence: float
    
    citations: List[CitationResponse]
    
    # Metrics
    total_latency_ms: int
    input_tokens: int
    output_tokens: int
    
    request_id: str
    timestamp: datetime


class DocumentUploadRequest(BaseModel):
    """Document upload metadata."""
    
    title: Optional[str] = None
    source_url: Optional[str] = None
    source_type: str = Field(default="policy_document")
    language: Optional[Language] = None
    department: Optional[str] = None
    published_date: Optional[datetime] = None


class DocumentUploadResponse(BaseModel):
    """Document upload response."""
    
    document_id: int
    title: str
    language: Language
    chunk_count: int
    status: str
    message: str


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    service: str
    version: str
    timestamp: datetime


class DocumentResponse(BaseModel):
    """Document metadata response."""
    
    id: int
    title: str
    language: str
    source_type: str
    source_url: Optional[str]
    department: Optional[str]
    published_date: Optional[datetime]
    chunk_count: int
    word_count: Optional[int]
    created_at: datetime


class DocumentListResponse(BaseModel):
    """List of documents with pagination."""
    
    documents: List[DocumentResponse]
    total: int
    limit: int
    offset: int
