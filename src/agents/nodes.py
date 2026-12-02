"""LangGraph node implementations for query processing pipeline."""

import time
from typing import Any, Dict

from src.agents.state import AnswerStatus, GraphState, Intent, RetrievedChunk
from src.core.logging import get_logger
from src.database.connection import get_db
from src.language.detector import Language, LanguageDetector
from src.retrieval.hybrid_search import HybridRetriever

logger = get_logger(__name__)


def detect_language_node(state: GraphState) -> Dict[str, Any]:
    """Detect query language and normalize text.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    start_time = time.time()
    logger.info("node_detect_language", query=state.original_query[:100])
    
    state.graph_path.append("detect_language")
    
    detector = LanguageDetector()
    
    # Normalize text
    normalized = detector.normalize_text(state.original_query)
    
    # Detect language
    detection_result = detector.detect(normalized)
    
    latency_ms = int((time.time() - start_time) * 1000)
    
    return {
        "normalized_query": normalized,
        "detected_language": detection_result.language,
        "script": detection_result.script,
        "language_confidence": detection_result.confidence,
        "is_code_mixed": detection_result.is_code_mixed,
        "language_detection_latency_ms": latency_ms,
        "graph_path": state.graph_path,
    }


def classify_intent_node(state: GraphState) -> Dict[str, Any]:
    """Classify query intent (QA, summarization, extraction, etc.).
    
    For MVP, we default to QA. Future versions can use classification model.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_classify_intent")
    state.graph_path.append("classify_intent")
    
    # Simple heuristic intent classification
    query_lower = state.normalized_query.lower()
    
    if any(word in query_lower for word in ["summarize", "summary", "सारांश", "सार"]):
        intent = Intent.SUMMARIZATION
    elif any(word in query_lower for word in ["compare", "difference", "तुलना"]):
        intent = Intent.DOCUMENT_COMPARISON
    elif any(word in query_lower for word in ["how many", "count", "किती", "संख्या"]):
        intent = Intent.ANALYTICS
    else:
        intent = Intent.QUESTION_ANSWERING
    
    return {
        "intent": intent,
        "intent_confidence": 0.8 if intent != Intent.QUESTION_ANSWERING else 1.0,
        "graph_path": state.graph_path,
    }


def retrieve_node(state: GraphState) -> Dict[str, Any]:
    """Retrieve relevant document chunks using hybrid search.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    start_time = time.time()
    logger.info("node_retrieve", language=state.detected_language.value)
    state.graph_path.append("retrieve")
    
    with get_db() as db:
        retriever = HybridRetriever(db)
        
        # Perform hybrid retrieval
        chunks = retriever.retrieve(
            query=state.normalized_query,
            language=state.detected_language,
            filters=state.filters
        )
    
    # Calculate retrieval quality score
    retrieval_score = sum(c.score for c in chunks) / len(chunks) if chunks else 0.0
    
    latency_ms = int((time.time() - start_time) * 1000)
    
    logger.info(
        "node_retrieve_complete",
        retrieved_count=len(chunks),
        avg_score=retrieval_score
    )
    
    return {
        "retrieved_chunks": chunks,
        "retrieval_score": retrieval_score,
        "retrieval_latency_ms": latency_ms,
        "graph_path": state.graph_path,
    }


def grade_evidence_node(state: GraphState) -> Dict[str, Any]:
    """Grade retrieved chunks for relevance and sufficiency.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_grade_evidence", chunk_count=len(state.retrieved_chunks))
    state.graph_path.append("grade_evidence")
    
    # Simple threshold-based grading
    # Future: Use LLM-based relevance scoring
    
    relevant_threshold = 0.3
    sufficient_count = 3
    
    relevant_chunks = [
        chunk for chunk in state.retrieved_chunks
        if chunk.score >= relevant_threshold
    ]
    
    evidence_sufficient = len(relevant_chunks) >= sufficient_count
    
    if evidence_sufficient:
        # Use top-k chunks
        from src.core.config import get_settings
        settings = get_settings()
        evidence_set = relevant_chunks[:settings.rerank_top_k]
    else:
        evidence_set = []
    
    logger.info(
        "node_grade_evidence_complete",
        relevant_count=len(relevant_chunks),
        evidence_sufficient=evidence_sufficient
    )
    
    return {
        "evidence_set": evidence_set,
        "evidence_sufficient": evidence_sufficient,
        "graph_path": state.graph_path,
    }


def rewrite_query_node(state: GraphState) -> Dict[str, Any]:
    """Rewrite query for better retrieval (corrective RAG).
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_rewrite_query", retry_count=state.retry_count)
    state.graph_path.append("rewrite_query")
    
    # Increment retry counter
    new_retry_count = state.retry_count + 1
    
    # Simple query expansion (future: use LLM)
    # For now, just add synonyms or rephrase
    original = state.normalized_query
    
    # Basic expansion strategy
    expanded_queries = [
        original,
        f"{original} माहिती",  # Add "information" in Marathi
        f"{original} तपशील",  # Add "details" in Marathi
    ]
    
    # Use the expanded version
    rewritten_query = expanded_queries[new_retry_count % len(expanded_queries)]
    
    logger.info("query_rewritten", original=original, rewritten=rewritten_query)
    
    return {
        "normalized_query": rewritten_query,
        "retry_count": new_retry_count,
        "retry_reason": "insufficient_evidence",
        "graph_path": state.graph_path,
    }


def generate_answer_node(state: GraphState) -> Dict[str, Any]:
    """Generate answer from evidence using LLM.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    start_time = time.time()
    logger.info("node_generate_answer", evidence_count=len(state.evidence_set))
    state.graph_path.append("generate_answer")
    
    # Build context from evidence
    context_parts = []
    for i, chunk in enumerate(state.evidence_set, 1):
        context_parts.append(
            f"[Document {i}: {chunk.document_title}]\n{chunk.text}\n"
        )
    context_text = "\n\n".join(context_parts)
    
    # Build prompt
    from src.llm.provider import get_llm_provider
    llm = get_llm_provider()
    
    system_prompt = """You are BhashaIQ, a multilingual government information assistant.
Your job is to answer questions based ONLY on the provided evidence documents.

Rules:
1. Answer in the same language as the question
2. Use ONLY information from the evidence documents
3. If the evidence doesn't support an answer, say "I don't have sufficient information"
4. Be concise and factual
5. Include source references in your answer"""
    
    user_prompt = f"""Question: {state.original_query}

Evidence Documents:
{context_text}

Answer the question based ONLY on the evidence above. If you cannot answer from the evidence, clearly state that."""
    
    # Generate answer
    response = llm.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.1,  # Low temperature for factual responses
    )
    
    generated_answer = response.get("content", "")
    input_tokens = response.get("input_tokens", 0)
    output_tokens = response.get("output_tokens", 0)
    
    latency_ms = int((time.time() - start_time) * 1000)
    
    logger.info(
        "node_generate_answer_complete",
        answer_length=len(generated_answer),
        tokens=input_tokens + output_tokens
    )
    
    return {
        "context_text": context_text,
        "generated_answer": generated_answer,
        "answer_language": state.detected_language,  # Same as query language
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "generation_latency_ms": latency_ms,
        "graph_path": state.graph_path,
    }


def verify_answer_node(state: GraphState) -> Dict[str, Any]:
    """Verify answer claims against evidence.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_verify_answer")
    state.graph_path.append("verify_answer")
    
    # Build citations from evidence
    from src.agents.state import Citation
    
    citations = []
    for chunk in state.evidence_set:
        citations.append(
            Citation(
                document_id=chunk.document_id,
                document_title=chunk.document_title,
                source_url=chunk.source_url,
                page_number=chunk.page_number,
                excerpt=chunk.text[:200],  # First 200 chars
                relevance_score=chunk.score
            )
        )
    
    # Simple verification: if we have evidence and generated an answer, mark as verified
    # Future: Use LLM-based claim extraction and verification
    if state.evidence_set and state.generated_answer and \
       "don't have" not in state.generated_answer.lower():
        answer_status = AnswerStatus.VERIFIED
    elif "don't have" in state.generated_answer.lower():
        answer_status = AnswerStatus.ABSTAINED
    else:
        answer_status = AnswerStatus.PARTIAL
    
    logger.info("node_verify_answer_complete", status=answer_status.value)
    
    return {
        "citations": citations,
        "answer_status": answer_status,
        "verified_claims": [],  # TODO: Implement claim-level verification
        "graph_path": state.graph_path,
    }


def abstain_node(state: GraphState) -> Dict[str, Any]:
    """Generate abstention response when evidence is insufficient.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_abstain", retry_count=state.retry_count)
    state.graph_path.append("abstain")
    
    # Generate transparent abstention message in query language
    if state.detected_language == Language.MARATHI:
        message = "माफ करा, या प्रश्नाचे उत्तर देण्यासाठी माझ्याकडे पुरेसा पुरावा नाही."
    elif state.detected_language == Language.HINDI:
        message = "क्षमा करें, इस प्रश्न का उत्तर देने के लिए मेरे पास पर्याप्त साक्ष्य नहीं है।"
    else:
        message = "I apologize, but I don't have sufficient evidence in the indexed documents to answer this question."
    
    return {
        "generated_answer": message,
        "answer_status": AnswerStatus.ABSTAINED,
        "final_response": message,
        "confidence_score": 0.0,
        "graph_path": state.graph_path,
    }


def format_response_node(state: GraphState) -> Dict[str, Any]:
    """Format final response with citations.
    
    Args:
        state: Current graph state
        
    Returns:
        State updates
    """
    logger.info("node_format_response", status=state.answer_status.value)
    state.graph_path.append("format_response")
    
    # Build final response
    response_parts = [state.generated_answer]
    
    # Add citations if available
    if state.citations:
        response_parts.append("\n\n**Sources:**")
        for i, citation in enumerate(state.citations, 1):
            source_line = f"{i}. {citation.document_title}"
            if citation.page_number:
                source_line += f" (Page {citation.page_number})"
            if citation.source_url:
                source_line += f"\n   {citation.source_url}"
            response_parts.append(source_line)
    
    final_response = "\n".join(response_parts)
    
    # Calculate confidence
    confidence_score = state.language_confidence * state.retrieval_score
    if state.answer_status == AnswerStatus.VERIFIED:
        confidence_score = min(1.0, confidence_score + 0.2)
    elif state.answer_status == AnswerStatus.ABSTAINED:
        confidence_score = 0.0
    
    return {
        "final_response": final_response,
        "confidence_score": confidence_score,
        "graph_path": state.graph_path,
    }
