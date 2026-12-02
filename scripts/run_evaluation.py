"""Run comprehensive evaluation on BhashaIQ system."""

import json
from pathlib import Path

from src.core.logging import get_logger, setup_logging
from src.database.connection import get_db
from src.evaluation.runner import EvaluationRunner
from src.evaluation.test_dataset import EVALUATION_DATASET

# Setup logging
setup_logging()
logger = get_logger(__name__)


def print_report(report):
    """Print evaluation report in readable format."""
    
    print("\n" + "=" * 80)
    print(f"BhashaIQ Evaluation Report")
    print("=" * 80)
    
    print(f"\nDataset: {report.dataset_name}")
    print(f"Total Questions: {report.total_questions}")
    print(f"Evaluation Time: {report.evaluation_time}")
    
    print("\n" + "-" * 80)
    print("OVERALL PERFORMANCE")
    print("-" * 80)
    
    print(f"\n✓ End-to-End Success Rate: {report.end_to_end_success_rate:.2%}")
    print(f"  - Retrieval Success: {report.retrieval_success_rate:.2%}")
    print(f"  - Generation Success: {report.generation_success_rate:.2%}")
    
    print(f"\n⏱  Performance:")
    print(f"  - Average Latency: {report.avg_latency_ms:.0f}ms")
    print(f"  - Median Latency: {report.median_latency_ms:.0f}ms")
    
    print("\n" + "-" * 80)
    print("RETRIEVAL METRICS")
    print("-" * 80)
    
    for metric, value in report.overall_retrieval_metrics.items():
        print(f"  {metric}: {value:.4f}")
    
    print("\n" + "-" * 80)
    print("GENERATION METRICS")
    print("-" * 80)
    
    for metric, value in report.overall_generation_metrics.items():
        print(f"  {metric}: {value:.4f}")
    
    print("\n" + "-" * 80)
    print("PERFORMANCE BY LANGUAGE")
    print("-" * 80)
    
    for lang, metrics in report.by_language.items():
        print(f"\n{lang.upper()}:")
        print(f"  Questions: {metrics['count']}")
        print(f"  Retrieval Success: {metrics['retrieval_success']:.2%}")
        print(f"  Generation Success: {metrics['generation_success']:.2%}")
        print(f"  Recall@5: {metrics['avg_recall@5']:.4f}")
        print(f"  Answer Relevance: {metrics['avg_answer_relevance']:.4f}")
    
    print("\n" + "-" * 80)
    print("PERFORMANCE BY QUESTION TYPE")
    print("-" * 80)
    
    for qtype, metrics in report.by_question_type.items():
        print(f"\n{qtype}:")
        print(f"  Questions: {metrics['count']}")
        print(f"  Retrieval Success: {metrics['retrieval_success']:.2%}")
        print(f"  Generation Success: {metrics['generation_success']:.2%}")
    
    print("\n" + "-" * 80)
    print("PERFORMANCE BY DIFFICULTY")
    print("-" * 80)
    
    for diff, metrics in report.by_difficulty.items():
        print(f"\n{diff}:")
        print(f"  Questions: {metrics['count']}")
        print(f"  Retrieval Success: {metrics['retrieval_success']:.2%}")
        print(f"  Generation Success: {metrics['generation_success']:.2%}")
    
    print("\n" + "-" * 80)
    print("SAMPLE RESULTS")
    print("-" * 80)
    
    # Show some example results
    for result in report.results[:5]:
        print(f"\n[{result.question_id}] {result.language.value}")
        print(f"Q: {result.question}")
        print(f"A: {result.generated_answer[:150]}...")
        print(f"Status: {result.answer_status}")
        print(f"Retrieval: {'✓' if result.retrieval_success else '✗'} | Generation: {'✓' if result.generation_success else '✗'}")
        print(f"Latency: {result.total_latency_ms}ms")
    
    print("\n" + "=" * 80)


def save_report_json(report, filepath: Path):
    """Save report as JSON."""
    
    # Convert to serializable format
    report_dict = {
        "dataset_name": report.dataset_name,
        "total_questions": report.total_questions,
        "evaluation_time": report.evaluation_time.isoformat(),
        "overall_metrics": {
            "retrieval": report.overall_retrieval_metrics,
            "generation": report.overall_generation_metrics,
        },
        "success_rates": {
            "retrieval": report.retrieval_success_rate,
            "generation": report.generation_success_rate,
            "end_to_end": report.end_to_end_success_rate,
        },
        "performance": {
            "avg_latency_ms": report.avg_latency_ms,
            "median_latency_ms": report.median_latency_ms,
        },
        "by_language": report.by_language,
        "by_question_type": report.by_question_type,
        "by_difficulty": report.by_difficulty,
        "individual_results": [
            {
                "question_id": r.question_id,
                "question": r.question,
                "language": r.language.value,
                "question_type": r.question_type.value,
                "retrieval_success": r.retrieval_success,
                "generation_success": r.generation_success,
                "retrieval_metrics": r.retrieval_metrics,
                "generation_metrics": r.generation_metrics,
                "latency_ms": r.total_latency_ms,
            }
            for r in report.results
        ]
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report_dict, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Report saved to: {filepath}")


def main():
    """Run evaluation."""
    
    print("\n" + "=" * 80)
    print("BhashaIQ Evaluation Framework")
    print("=" * 80)
    
    # Print dataset statistics
    stats = EVALUATION_DATASET.statistics()
    print(f"\nDataset: {EVALUATION_DATASET.name}")
    print(f"Total Questions: {stats['total']}")
    print(f"\nBy Language:")
    for lang, count in stats['by_language'].items():
        print(f"  {lang}: {count}")
    print(f"\nBy Type:")
    for qtype, count in stats['by_type'].items():
        print(f"  {qtype}: {count}")
    print(f"\nBy Difficulty:")
    for diff, count in stats['by_difficulty'].items():
        print(f"  {diff}: {count}")
    
    print("\n" + "=" * 80)
    
    # Confirm
    proceed = input("\nProceed with evaluation? (y/n): ")
    if proceed.lower() != 'y':
        print("Evaluation cancelled.")
        return
    
    # Run evaluation
    print("\nStarting evaluation...")
    print("This may take several minutes depending on the number of questions.\n")
    
    try:
        with get_db() as db:
            runner = EvaluationRunner(db)
            report = runner.evaluate_dataset(
                EVALUATION_DATASET,
                max_questions=None  # Evaluate all questions
            )
        
        # Print report
        print_report(report)
        
        # Save report
        output_dir = Path("evaluation_results")
        output_dir.mkdir(exist_ok=True)
        
        timestamp = report.evaluation_time.strftime("%Y%m%d_%H%M%S")
        json_path = output_dir / f"evaluation_report_{timestamp}.json"
        save_report_json(report, json_path)
        
        print(f"\n✓ Evaluation completed successfully!")
        print(f"\nKey Findings:")
        print(f"  • End-to-End Success: {report.end_to_end_success_rate:.1%}")
        print(f"  • Best Language: {max(report.by_language.items(), key=lambda x: x[1]['retrieval_success'])[0]}")
        print(f"  • Average Latency: {report.avg_latency_ms:.0f}ms")
        
    except Exception as e:
        logger.error("evaluation_failed", error=str(e))
        print(f"\n✗ Evaluation failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
