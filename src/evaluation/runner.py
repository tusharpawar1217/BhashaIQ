"""Evaluation runner for BhashaIQ system."""

import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from src.agents.graph import get_graph
from src.agents.state import create_initial_state
from src.core.logging import get_logger
from src.database.connection import get_db
from src.evaluation.dataset import EvaluationDataset, EvaluationQuestion, QuestionType
from src.evaluation.metrics import evaluate_generation, evaluate_retrieval
from src.language.detector import Language

logger = get_logger(__name__)


@dataclass
class QuestionResult:
    """Result for a single evaluation question."""
    
    question_id: str
    question: str
    language: Language
    question_type: QuestionType
    
    # Retrieval results
    retrieved_doc_ids: List[int]
    retrieval_metrics: Dict[str, float]
    
    # Generation results
    generated_answer: str
    answer_status: str
    generation_metrics: Dict[str, float]
    
    # Timing
    total_latency_ms: int
    
    # Success indicators
    retrieval_success: bool  # Did we retrieve relevant docs?
    generation_success: bool  # Did answer contain expected keywords?
    
    errors: List[str] = field(default_factory=list)


@dataclass
class EvaluationReport:
    """Complete evaluation report."""
    
    dataset_name: str
    total_questions: int
    evaluation_time: datetime
    
    # Per-question results
    results: List[QuestionResult]
    
    # Aggregate metrics
    overall_retrieval_metrics: Dict[str, float]
    overall_generation_metrics: Dict[str, float]
    
    # Breakdown by category
    by_language: Dict[str, Dict[str, float]]
    by_question_type: Dict[str, Dict[str, float]]
    by_difficulty: Dict[str, Dict[str, float]]
    
    # Success rates
    retrieval_success_rate: float
    generation_success_rate: float
    end_to_end_success_rate: float
    
    # Performance stats
    avg_latency_ms: float
    median_latency_ms: float


class EvaluationRunner:
    """Run evaluation on BhashaIQ system."""

    def __init__(self, db: Session):
        """Initialize evaluation runner.
        
        Args:
            db: Database session
        """
        self.db = db
        self.graph = get_graph()
        logger.info("evaluation_runner_initialized")

    def evaluate_dataset(
        self,
        dataset: EvaluationDataset,
        max_questions: Optional[int] = None
    ) -> EvaluationReport:
        """Evaluate entire dataset.
        
        Args:
            dataset: Evaluation dataset
            max_questions: Optional limit on number of questions
            
        Returns:
            Evaluation report
        """
        logger.info(
            "starting_evaluation",
            dataset=dataset.name,
            total_questions=len(dataset.questions)
        )
        
        questions = dataset.questions[:max_questions] if max_questions else dataset.questions
        results = []
        
        for i, question in enumerate(questions, 1):
            logger.info(
                "evaluating_question",
                index=i,
                total=len(questions),
                question_id=question.id
            )
            
            try:
                result = self.evaluate_question(question)
                results.append(result)
            except Exception as e:
                logger.error(
                    "question_evaluation_failed",
                    question_id=question.id,
                    error=str(e)
                )
                # Create error result
                results.append(
                    QuestionResult(
                        question_id=question.id,
                        question=question.question,
                        language=question.language,
                        question_type=question.question_type,
                        retrieved_doc_ids=[],
                        retrieval_metrics={},
                        generated_answer="",
                        answer_status="error",
                        generation_metrics={},
                        total_latency_ms=0,
                        retrieval_success=False,
                        generation_success=False,
                        errors=[str(e)]
                    )
                )
        
        # Generate report
        report = self._generate_report(dataset, results)
        
        logger.info("evaluation_completed", success_rate=report.end_to_end_success_rate)
        return report

    def evaluate_question(self, question: EvaluationQuestion) -> QuestionResult:
        """Evaluate single question.
        
        Args:
            question: Evaluation question
            
        Returns:
            Question result
        """
        start_time = time.time()
        
        # Create initial state
        state = create_initial_state(
            query=question.question,
            session_id=f"eval_{question.id}",
            request_id=question.id
        )
        
        # Run through graph
        result_state = self.graph.invoke(state)
        
        total_latency_ms = int((time.time() - start_time) * 1000)
        
        # Extract retrieved document IDs
        retrieved_doc_ids = [
            chunk.document_id
            for chunk in result_state.get("retrieved_chunks", [])
        ]
        
        # Evaluate retrieval
        retrieval_metrics = evaluate_retrieval(
            retrieved_ids=retrieved_doc_ids,
            relevant_ids=question.relevant_document_ids
        )
        
        # Check retrieval success (did we get at least one relevant doc?)
        retrieval_success = any(
            doc_id in question.relevant_document_ids
            for doc_id in retrieved_doc_ids[:5]  # Top-5
        )
        
        # Extract generated answer
        generated_answer = result_state.get("final_response", "")
        answer_status = result_state.get("answer_status", "").value if hasattr(result_state.get("answer_status", ""), "value") else str(result_state.get("answer_status", ""))
        
        # Get retrieved contexts
        retrieved_contexts = [
            chunk.text
            for chunk in result_state.get("evidence_set", [])
        ]
        
        # Get citations
        citations = result_state.get("citations", [])
        cited_doc_ids = [cit.document_id for cit in citations]
        
        # Evaluate generation
        generation_metrics = evaluate_generation(
            generated_answer=generated_answer,
            expected_keywords=question.expected_answer_keywords,
            retrieved_contexts=retrieved_contexts,
            generated_citations=cited_doc_ids,
            actual_source_docs=question.relevant_document_ids
        )
        
        # Check generation success (keyword matching)
        generation_success = generation_metrics["answer_relevance"] >= 0.5
        
        return QuestionResult(
            question_id=question.id,
            question=question.question,
            language=question.language,
            question_type=question.question_type,
            retrieved_doc_ids=retrieved_doc_ids,
            retrieval_metrics=retrieval_metrics,
            generated_answer=generated_answer,
            answer_status=answer_status,
            generation_metrics=generation_metrics,
            total_latency_ms=total_latency_ms,
            retrieval_success=retrieval_success,
            generation_success=generation_success,
        )

    def _generate_report(
        self,
        dataset: EvaluationDataset,
        results: List[QuestionResult]
    ) -> EvaluationReport:
        """Generate evaluation report from results.
        
        Args:
            dataset: Evaluation dataset
            results: Question results
            
        Returns:
            Evaluation report
        """
        # Calculate overall metrics
        overall_retrieval = self._aggregate_metrics(
            [r.retrieval_metrics for r in results]
        )
        overall_generation = self._aggregate_metrics(
            [r.generation_metrics for r in results]
        )
        
        # Calculate success rates
        retrieval_success_rate = sum(r.retrieval_success for r in results) / len(results)
        generation_success_rate = sum(r.generation_success for r in results) / len(results)
        end_to_end_success = sum(
            r.retrieval_success and r.generation_success
            for r in results
        ) / len(results)
        
        # Breakdown by categories
        by_language = self._breakdown_by_category(
            results, lambda r: r.language.value
        )
        by_question_type = self._breakdown_by_category(
            results, lambda r: r.question_type.value
        )
        
        # Get difficulties from dataset
        difficulty_map = {q.id: q.difficulty for q in dataset.questions}
        by_difficulty = self._breakdown_by_category(
            results, lambda r: difficulty_map.get(r.question_id, "unknown")
        )
        
        # Performance stats
        latencies = [r.total_latency_ms for r in results]
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        median_latency = sorted(latencies)[len(latencies) // 2] if latencies else 0
        
        return EvaluationReport(
            dataset_name=dataset.name,
            total_questions=len(results),
            evaluation_time=datetime.utcnow(),
            results=results,
            overall_retrieval_metrics=overall_retrieval,
            overall_generation_metrics=overall_generation,
            by_language=by_language,
            by_question_type=by_question_type,
            by_difficulty=by_difficulty,
            retrieval_success_rate=retrieval_success_rate,
            generation_success_rate=generation_success_rate,
            end_to_end_success_rate=end_to_end_success,
            avg_latency_ms=avg_latency,
            median_latency_ms=median_latency,
        )

    def _aggregate_metrics(self, metrics_list: List[Dict[str, float]]) -> Dict[str, float]:
        """Aggregate metrics across multiple results.
        
        Args:
            metrics_list: List of metric dictionaries
            
        Returns:
            Aggregated metrics
        """
        if not metrics_list:
            return {}
        
        # Get all metric keys
        all_keys = set()
        for metrics in metrics_list:
            all_keys.update(metrics.keys())
        
        # Calculate averages
        aggregated = {}
        for key in all_keys:
            values = [m.get(key, 0.0) for m in metrics_list]
            aggregated[key] = sum(values) / len(values)
        
        return aggregated

    def _breakdown_by_category(
        self,
        results: List[QuestionResult],
        category_fn
    ) -> Dict[str, Dict[str, float]]:
        """Break down metrics by category.
        
        Args:
            results: Question results
            category_fn: Function to extract category from result
            
        Returns:
            Metrics by category
        """
        from collections import defaultdict
        
        by_category = defaultdict(list)
        
        for result in results:
            category = category_fn(result)
            by_category[category].append(result)
        
        breakdown = {}
        for category, category_results in by_category.items():
            breakdown[category] = {
                "count": len(category_results),
                "retrieval_success": sum(r.retrieval_success for r in category_results) / len(category_results),
                "generation_success": sum(r.generation_success for r in category_results) / len(category_results),
                "avg_recall@5": sum(r.retrieval_metrics.get("recall@5", 0) for r in category_results) / len(category_results),
                "avg_answer_relevance": sum(r.generation_metrics.get("answer_relevance", 0) for r in category_results) / len(category_results),
            }
        
        return breakdown
