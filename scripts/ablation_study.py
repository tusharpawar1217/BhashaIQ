"""Ablation study comparing different retrieval strategies."""

import json
from pathlib import Path
from typing import List

from src.core.logging import get_logger, setup_logging
from src.database.connection import get_db
from src.evaluation.runner import EvaluationRunner
from src.evaluation.test_dataset import EVALUATION_DATASET

setup_logging()
logger = get_logger(__name__)


class AblationConfig:
    """Configuration for ablation experiment."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description


def run_ablation_study():
    """Run ablation study comparing retrieval strategies.
    
    Experiments:
    A. BM25 only
    B. Dense retrieval only  
    C. Hybrid (BM25 + Dense + RRF)
    D. Hybrid + Reranker (future)
    E. Hybrid + Query Expansion
    """
    
    print("\n" + "=" * 80)
    print("BhashaIQ Ablation Study")
    print("=" * 80)
    
    print("\nThis study compares different retrieval strategies:")
    print("  A. BM25 only (lexical)")
    print("  B. Dense only (semantic)")
    print("  C. Hybrid (BM25 + Dense + RRF) [CURRENT]")
    print("  D. Hybrid + Reranker [NOT IMPLEMENTED]")
    print("  E. Hybrid + Query Expansion [FUTURE]")
    
    print("\nNote: Currently only Configuration C (Hybrid) is fully implemented.")
    print("This script will run evaluation on the current system.")
    print("\nFuture implementations can compare multiple configurations.")
    
    print("\n" + "=" * 80)
    
    proceed = input("\nRun evaluation on current hybrid system? (y/n): ")
    if proceed.lower() != 'y':
        print("Ablation study cancelled.")
        return
    
    # Run evaluation on current system
    print("\nRunning evaluation on Hybrid (BM25 + Dense + RRF) configuration...")
    
    try:
        with get_db() as db:
            runner = EvaluationRunner(db)
            report = runner.evaluate_dataset(EVALUATION_DATASET)
        
        # Save results
        output_dir = Path("ablation_results")
        output_dir.mkdir(exist_ok=True)
        
        timestamp = report.evaluation_time.strftime("%Y%m%d_%H%M%S")
        
        result = {
            "configuration": "Hybrid (BM25 + Dense + RRF)",
            "timestamp": timestamp,
            "metrics": {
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
            },
            "by_language": report.by_language,
        }
        
        json_path = output_dir / f"ablation_hybrid_{timestamp}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Results saved to: {json_path}")
        
        print("\n" + "=" * 80)
        print("RESULTS SUMMARY")
        print("=" * 80)
        
        print(f"\nConfiguration: Hybrid (BM25 + Dense + RRF)")
        print(f"\nRetrieval Metrics:")
        for metric, value in report.overall_retrieval_metrics.items():
            print(f"  {metric}: {value:.4f}")
        
        print(f"\nSuccess Rates:")
        print(f"  Retrieval: {report.retrieval_success_rate:.2%}")
        print(f"  Generation: {report.generation_success_rate:.2%}")
        print(f"  End-to-End: {report.end_to_end_success_rate:.2%}")
        
        print(f"\nPerformance:")
        print(f"  Average Latency: {report.avg_latency_ms:.0f}ms")
        
        print("\n" + "=" * 80)
        print("\nTo implement full ablation study:")
        print("1. Modify hybrid_search.py to support different retrieval modes")
        print("2. Create separate configurations for BM25-only and Dense-only")
        print("3. Run this script for each configuration")
        print("4. Compare results to identify best approach")
        
        print("\nExpected insights:")
        print("  • BM25 performs better on exact keyword matches")
        print("  • Dense performs better on semantic similarity")
        print("  • Hybrid combines strengths of both")
        print("  • Reranker improves precision at top ranks")
        
    except Exception as e:
        logger.error("ablation_study_failed", error=str(e))
        print(f"\n✗ Ablation study failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_ablation_study()
