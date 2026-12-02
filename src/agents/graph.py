"""LangGraph workflow construction."""

from typing import Literal

from langgraph.graph import StateGraph, END

from src.agents.nodes import (
    abstain_node,
    classify_intent_node,
    detect_language_node,
    format_response_node,
    generate_answer_node,
    grade_evidence_node,
    retrieve_node,
    rewrite_query_node,
    verify_answer_node,
)
from src.agents.state import GraphState
from src.core.logging import get_logger

logger = get_logger(__name__)


def should_retrieve_again(state: GraphState) -> Literal["retrieve", "abstain"]:
    """Decide whether to retry retrieval or abstain.
    
    Args:
        state: Current graph state
        
    Returns:
        Next node name
    """
    if state.retry_count >= state.max_retries:
        logger.info("max_retries_reached", count=state.retry_count)
        return "abstain"
    else:
        logger.info("retrying_retrieval", attempt=state.retry_count + 1)
        return "retrieve"


def should_generate_or_rewrite(state: GraphState) -> Literal["generate", "rewrite"]:
    """Decide whether to generate answer or rewrite query.
    
    Args:
        state: Current graph state
        
    Returns:
        Next node name
    """
    if state.evidence_sufficient:
        return "generate"
    else:
        return "rewrite"


def build_graph() -> StateGraph:
    """Build the BhashaIQ query processing graph.
    
    Returns:
        Compiled StateGraph
    """
    logger.info("building_langgraph")
    
    # Initialize graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("detect_language", detect_language_node)
    workflow.add_node("classify_intent", classify_intent_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("grade_evidence", grade_evidence_node)
    workflow.add_node("rewrite", rewrite_query_node)
    workflow.add_node("generate", generate_answer_node)
    workflow.add_node("verify", verify_answer_node)
    workflow.add_node("abstain", abstain_node)
    workflow.add_node("format_response", format_response_node)
    
    # Define edges
    workflow.set_entry_point("detect_language")
    
    workflow.add_edge("detect_language", "classify_intent")
    workflow.add_edge("classify_intent", "retrieve")
    workflow.add_edge("retrieve", "grade_evidence")
    
    # Conditional: generate or rewrite based on evidence
    workflow.add_conditional_edges(
        "grade_evidence",
        should_generate_or_rewrite,
        {
            "generate": "generate",
            "rewrite": "rewrite",
        }
    )
    
    # Conditional: retry retrieval or abstain
    workflow.add_conditional_edges(
        "rewrite",
        should_retrieve_again,
        {
            "retrieve": "retrieve",
            "abstain": "abstain",
        }
    )
    
    workflow.add_edge("generate", "verify")
    workflow.add_edge("verify", "format_response")
    workflow.add_edge("format_response", END)
    workflow.add_edge("abstain", END)
    
    # Compile graph
    app = workflow.compile()
    
    logger.info("langgraph_built")
    return app


# Global graph instance (lazy loaded)
_graph_app = None


def get_graph():
    """Get compiled graph instance (cached).
    
    Returns:
        Compiled StateGraph
    """
    global _graph_app
    if _graph_app is None:
        _graph_app = build_graph()
    return _graph_app
