"""Retrieval and generation evaluation metrics."""

import math
from typing import List, Set

import numpy as np

from src.core.logging import get_logger

logger = get_logger(__name__)


class RetrievalMetrics:
    """Metrics for evaluating retrieval quality."""

    @staticmethod
    def recall_at_k(retrieved_ids: List[int], relevant_ids: Set[int], k: int) -> float:
        """Calculate Recall@K.
        
        Measures what fraction of relevant documents are retrieved in top-k.
        
        Args:
            retrieved_ids: List of retrieved document IDs (ordered by rank)
            relevant_ids: Set of ground-truth relevant document IDs
            k: Cutoff rank
            
        Returns:
            Recall@K score (0-1)
        """
        if not relevant_ids:
            return 0.0
        
        retrieved_set = set(retrieved_ids[:k])
        relevant_retrieved = retrieved_set.intersection(relevant_ids)
        
        return len(relevant_retrieved) / len(relevant_ids)

    @staticmethod
    def precision_at_k(retrieved_ids: List[int], relevant_ids: Set[int], k: int) -> float:
        """Calculate Precision@K.
        
        Measures what fraction of retrieved documents are relevant in top-k.
        
        Args:
            retrieved_ids: List of retrieved document IDs
            relevant_ids: Set of ground-truth relevant document IDs
            k: Cutoff rank
            
        Returns:
            Precision@K score (0-1)
        """
        if k == 0:
            return 0.0
        
        retrieved_set = set(retrieved_ids[:k])
        relevant_retrieved = retrieved_set.intersection(relevant_ids)
        
        return len(relevant_retrieved) / k

    @staticmethod
    def mean_reciprocal_rank(retrieved_ids: List[int], relevant_ids: Set[int]) -> float:
        """Calculate Mean Reciprocal Rank (MRR).
        
        Measures rank of first relevant document.
        
        Args:
            retrieved_ids: List of retrieved document IDs
            relevant_ids: Set of ground-truth relevant document IDs
            
        Returns:
            MRR score (0-1)
        """
        for rank, doc_id in enumerate(retrieved_ids, 1):
            if doc_id in relevant_ids:
                return 1.0 / rank
        
        return 0.0

    @staticmethod
    def average_precision(retrieved_ids: List[int], relevant_ids: Set[int]) -> float:
        """Calculate Average Precision (AP).
        
        Average of precision values at each relevant document position.
        
        Args:
            retrieved_ids: List of retrieved document IDs
            relevant_ids: Set of ground-truth relevant document IDs
            
        Returns:
            AP score (0-1)
        """
        if not relevant_ids:
            return 0.0
        
        precisions = []
        relevant_count = 0
        
        for rank, doc_id in enumerate(retrieved_ids, 1):
            if doc_id in relevant_ids:
                relevant_count += 1
                precision = relevant_count / rank
                precisions.append(precision)
        
        if not precisions:
            return 0.0
        
        return sum(precisions) / len(relevant_ids)

    @staticmethod
    def ndcg_at_k(
        retrieved_ids: List[int],
        relevant_ids: Set[int],
        k: int,
        relevance_scores: dict = None
    ) -> float:
        """Calculate Normalized Discounted Cumulative Gain (nDCG@K).
        
        Measures ranking quality with position discount.
        
        Args:
            retrieved_ids: List of retrieved document IDs
            relevant_ids: Set of ground-truth relevant document IDs
            k: Cutoff rank
            relevance_scores: Optional dict mapping doc_id to relevance score (0-3)
                             If None, binary relevance (1 or 0) is used
            
        Returns:
            nDCG@K score (0-1)
        """
        # Calculate DCG
        dcg = 0.0
        for rank, doc_id in enumerate(retrieved_ids[:k], 1):
            if doc_id in relevant_ids:
                rel = relevance_scores.get(doc_id, 1.0) if relevance_scores else 1.0
                dcg += rel / math.log2(rank + 1)
        
        # Calculate IDCG (ideal DCG)
        if relevance_scores:
            ideal_relevances = sorted(
                [relevance_scores.get(doc_id, 0) for doc_id in relevant_ids],
                reverse=True
            )
        else:
            ideal_relevances = [1.0] * len(relevant_ids)
        
        idcg = 0.0
        for rank, rel in enumerate(ideal_relevances[:k], 1):
            if rel > 0:
                idcg += rel / math.log2(rank + 1)
        
        if idcg == 0:
            return 0.0
        
        return dcg / idcg


class GenerationMetrics:
    """Metrics for evaluating generated answers."""

    @staticmethod
    def answer_relevance_simple(
        generated_answer: str,
        question: str,
        expected_keywords: List[str]
    ) -> float:
        """Simple keyword-based answer relevance.
        
        Args:
            generated_answer: Generated answer text
            question: Original question
            expected_keywords: List of expected keywords in answer
            
        Returns:
            Relevance score (0-1)
        """
        if not expected_keywords:
            return 1.0  # No keywords to check
        
        answer_lower = generated_answer.lower()
        
        keyword_matches = sum(
            1 for keyword in expected_keywords
            if keyword.lower() in answer_lower
        )
        
        return keyword_matches / len(expected_keywords)

    @staticmethod
    def faithfulness_score(
        generated_answer: str,
        retrieved_contexts: List[str]
    ) -> float:
        """Measure faithfulness to retrieved context (simple version).
        
        Checks if answer contains information from retrieved contexts.
        
        Args:
            generated_answer: Generated answer text
            retrieved_contexts: List of retrieved context texts
            
        Returns:
            Faithfulness score (0-1)
        """
        if not retrieved_contexts:
            return 0.0
        
        # Simple approach: check for substring overlap
        answer_lower = generated_answer.lower()
        
        # Extract meaningful phrases from contexts (3+ words)
        context_phrases = []
        for context in retrieved_contexts:
            words = context.lower().split()
            for i in range(len(words) - 2):
                phrase = " ".join(words[i:i+3])
                context_phrases.append(phrase)
        
        if not context_phrases:
            return 0.0
        
        # Count how many context phrases appear in answer
        matches = sum(1 for phrase in context_phrases if phrase in answer_lower)
        
        return min(1.0, matches / (len(context_phrases) * 0.1))  # Normalize

    @staticmethod
    def citation_accuracy(
        generated_citations: List[int],
        actual_source_docs: Set[int]
    ) -> float:
        """Measure citation accuracy.
        
        Args:
            generated_citations: Document IDs cited in answer
            actual_source_docs: Document IDs actually used for generation
            
        Returns:
            Citation accuracy (0-1)
        """
        if not actual_source_docs:
            return 1.0 if not generated_citations else 0.0
        
        cited_set = set(generated_citations)
        correct_citations = cited_set.intersection(actual_source_docs)
        
        # Precision of citations
        precision = (
            len(correct_citations) / len(cited_set)
            if cited_set else 0.0
        )
        
        # Recall of citations
        recall = len(correct_citations) / len(actual_source_docs)
        
        # F1 score
        if precision + recall == 0:
            return 0.0
        
        return 2 * (precision * recall) / (precision + recall)


def evaluate_retrieval(
    retrieved_ids: List[int],
    relevant_ids: Set[int],
    k_values: List[int] = None
) -> dict:
    """Comprehensive retrieval evaluation.
    
    Args:
        retrieved_ids: Retrieved document IDs (ranked)
        relevant_ids: Ground-truth relevant document IDs
        k_values: K values for metrics (default: [1, 3, 5, 10])
        
    Returns:
        Dictionary of metric scores
    """
    if k_values is None:
        k_values = [1, 3, 5, 10]
    
    metrics = RetrievalMetrics()
    results = {}
    
    # Recall@K
    for k in k_values:
        results[f"recall@{k}"] = metrics.recall_at_k(retrieved_ids, relevant_ids, k)
    
    # Precision@K
    for k in k_values:
        results[f"precision@{k}"] = metrics.precision_at_k(retrieved_ids, relevant_ids, k)
    
    # MRR
    results["mrr"] = metrics.mean_reciprocal_rank(retrieved_ids, relevant_ids)
    
    # MAP
    results["map"] = metrics.average_precision(retrieved_ids, relevant_ids)
    
    # nDCG@K
    for k in k_values:
        results[f"ndcg@{k}"] = metrics.ndcg_at_k(retrieved_ids, relevant_ids, k)
    
    return results


def evaluate_generation(
    generated_answer: str,
    expected_keywords: List[str],
    retrieved_contexts: List[str],
    generated_citations: List[int],
    actual_source_docs: Set[int]
) -> dict:
    """Comprehensive generation evaluation.
    
    Args:
        generated_answer: Generated answer text
        expected_keywords: Expected keywords in answer
        retrieved_contexts: Retrieved context texts
        generated_citations: Cited document IDs
        actual_source_docs: Actual source document IDs
        
    Returns:
        Dictionary of metric scores
    """
    metrics = GenerationMetrics()
    
    return {
        "answer_relevance": metrics.answer_relevance_simple(
            generated_answer, "", expected_keywords
        ),
        "faithfulness": metrics.faithfulness_score(
            generated_answer, retrieved_contexts
        ),
        "citation_accuracy": metrics.citation_accuracy(
            generated_citations, actual_source_docs
        ),
    }
