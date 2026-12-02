"""LangGraph state definitions with typed fields."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from src.language.detector import Language, Script


class Intent(str, Enum):
    """Query intent classification."""
    QUESTION_ANSWERING = "qa"
    SUMMARIZATION = "summary"
    INFORMATION_EXTRACTION = "extraction"
    DOCUMENT_COMPARISON = "comparison"
    ANALYTICS = "analytics"
    SEARCH = "search"
    UNKNOWN = "unknown"


class AnswerStatus(str, Enum):
    """Final answer verification status."""
    VERIFIED = "verified"  # All claims supported by evidence
    PARTIAL = "partial"  # Some claims supported
    ABSTAINED = "abstained"  # Insufficient evidence
    ERROR = "error"  # Processing error


@dataclass
class RetrievedChunk:
    """Retrieved document chunk with metadata."""
    chunk_id: int
    document_id: int
    text: str
    score: float
    language: Language
    page_number: Optional[int]
    source_url: Optional[str]
    document_title: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Citation:
    """Source citation for generated answer."""
    document_id: int
    document_title: str
    source_url: Optional[str]
    page_number: Optional[int]
    excerpt: str
    relevance_score: float


@dataclass
class VerifiedClaim:
    """Individual claim with evidence verification."""
    claim_text: str
    is_supported: bool
    supporting_chunks: list[int]  # Chunk IDs
    confidence: float


@dataclass
class GraphState:
    """Complete LangGraph state for BhashaIQ query pipeline.
    
    This typed state flows through all graph nodes and tracks the complete
    query processing lifecycle with observability.
    """

    # === Input ===
    original_query: str = ""
    session_id: str = ""
    user_id: Optional[str] = None

    # === Language Understanding ===
    detected_language: Language = Language.UNKNOWN
    script: Script = Script.UNKNOWN
    language_confidence: float = 0.0
    is_code_mixed: bool = False
    normalized_query: str = ""
    transliterated_query: Optional[str] = None  # For Romanized input

    # === Intent & Planning ===
    intent: Intent = Intent.UNKNOWN
    intent_confidence: float = 0.0
    query_variants: list[str] = field(default_factory=list)
    filters: dict[str, Any] = field(default_factory=dict)  # Date, department, etc.

    # === Retrieval ===
    retrieved_chunks: list[RetrievedChunk] = field(default_factory=list)
    reranked_chunks: list[RetrievedChunk] = field(default_factory=list)
    retrieval_score: float = 0.0  # Overall retrieval quality
    retrieval_strategy: str = "hybrid"  # hybrid, bm25, dense

    # === Retry Logic ===
    retry_count: int = 0
    max_retries: int = 2
    retry_reason: Optional[str] = None

    # === Evidence & Context ===
    evidence_set: list[RetrievedChunk] = field(default_factory=list)
    evidence_sufficient: bool = False
    context_text: str = ""  # Final context passed to LLM

    # === Generation ===
    generated_answer: str = ""
    answer_language: Language = Language.UNKNOWN  # Language of generated answer

    # === Verification ===
    verified_claims: list[VerifiedClaim] = field(default_factory=list)
    citations: list[Citation] = field(default_factory=list)
    answer_status: AnswerStatus = AnswerStatus.ERROR

    # === Output ===
    final_response: str = ""
    confidence_score: float = 0.0

    # === Observability & Metrics ===
    request_id: str = ""
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None

    # Latency tracking (milliseconds)
    language_detection_latency_ms: int = 0
    retrieval_latency_ms: int = 0
    rerank_latency_ms: int = 0
    generation_latency_ms: int = 0
    verification_latency_ms: int = 0
    total_latency_ms: int = 0

    # Token usage
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0

    # Error tracking
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    # === Metadata ===
    metadata: dict[str, Any] = field(default_factory=dict)
    graph_path: list[str] = field(default_factory=list)  # Nodes visited


def create_initial_state(
    query: str,
    session_id: str,
    user_id: Optional[str] = None,
    request_id: Optional[str] = None,
) -> GraphState:
    """Create initial state for new query.
    
    Args:
        query: User query text
        session_id: Session identifier
        user_id: Optional user identifier
        request_id: Optional request tracking ID
        
    Returns:
        Initialized GraphState
    """
    import uuid

    return GraphState(
        original_query=query,
        session_id=session_id,
        user_id=user_id,
        request_id=request_id or str(uuid.uuid4()),
        start_time=datetime.utcnow(),
    )
