# BhashaIQ Evaluation Framework

Comprehensive evaluation system for measuring retrieval and generation quality across multilingual government documents.

---

## Overview

This evaluation framework provides:
- **60+ Test Questions** across Marathi, Hindi, and English
- **10+ Retrieval Metrics** (Recall@K, MRR, MAP, nDCG)
- **3 Generation Metrics** (Answer Relevance, Faithfulness, Citation Accuracy)
- **Ablation Study Support** for comparing retrieval strategies
- **Detailed Reporting** with breakdowns by language, type, and difficulty

---

## Test Dataset

### Statistics

- **Total Questions:** 60+
- **Languages:** Marathi (28), Hindi (20), English (10+), Cross-lingual (4)
- **Question Types:**
  - Factual: Specific fact extraction
  - Numerical: Number/quantity extraction  
  - Temporal: Date/time questions
  - Comparison: Multi-document comparison
  - Unanswerable: No answer in documents (should abstain)
  - Cross-lingual: Query and document in different languages

- **Difficulty Levels:** Easy, Medium, Hard
- **Special Categories:** Multi-hop reasoning, Code-mixed (Hinglish), Romanized Marathi

### Sample Questions

**Marathi (Easy):**
```
Q: महाराष्ट्रात किती नवीन शाळा बांधल्या जातील?
Expected: "500 शाळा"
Relevant Doc: Maharashtra Education Scheme
```

**Hindi (Medium):**
```
Q: योजना से कितने किसान परिवारों को लाभ मिलेगा?
Expected: "14 करोड़"
Relevant Doc: PM-KISAN Scheme
```

**English (Numerical):**
```
Q: How many villages will be connected with fiber optic cables?
Expected: "45,000 villages"
Relevant Doc: Digital India Policy
```

**Cross-lingual (Hard):**
```
Q: What is the scholarship amount for students? (English query, Marathi doc)
Expected: "1000 or 2000 rupees"
Relevant Doc: Maharashtra Education Scheme
```

**Unanswerable:**
```
Q: What is the population of Maharashtra?
Expected: System should abstain (not in documents)
```

---

## Metrics

### Retrieval Metrics

**Recall@K**: Fraction of relevant documents retrieved in top-K
```
Recall@K = |Retrieved ∩ Relevant| / |Relevant|
```

**Precision@K**: Fraction of top-K that are relevant
```
Precision@K = |Retrieved@K ∩ Relevant| / K
```

**Mean Reciprocal Rank (MRR)**: Inverse rank of first relevant document
```
MRR = 1 / rank_of_first_relevant_doc
```

**Mean Average Precision (MAP)**: Average of precision at each relevant position
```
MAP = (Σ Precision@i) / |Relevant|
```

**Normalized Discounted Cumulative Gain (nDCG@K)**: Position-discounted relevance
```
DCG@K = Σ (rel_i / log2(i+1))
nDCG@K = DCG@K / IDCG@K
```

### Generation Metrics

**Answer Relevance**: Keyword matching with expected answer
```
Relevance = |Keywords in Answer| / |Expected Keywords|
```

**Faithfulness**: Overlap with retrieved contexts
```
Faithfulness = Context phrases in answer / Total context phrases
```

**Citation Accuracy**: F1 score of cited vs actual sources
```
Citation F1 = 2 * (Precision * Recall) / (Precision + Recall)
```

---

## Running Evaluation

### Full Evaluation

```bash
# Make sure documents are uploaded first
python scripts/test_upload.py

# Run comprehensive evaluation
python scripts/run_evaluation.py
```

This will:
1. Load 60+ test questions
2. Run each through BhashaIQ pipeline
3. Calculate retrieval and generation metrics
4. Generate detailed report
5. Save results to `evaluation_results/evaluation_report_TIMESTAMP.json`

**Expected Output:**
```
BhashaIQ Evaluation Report
================================================================================

Dataset: BhashaIQ Evaluation Dataset v1
Total Questions: 62
Evaluation Time: 2026-12-02 21:30:00

OVERALL PERFORMANCE
--------------------------------------------------------------------------------

✓ End-to-End Success Rate: 72.5%
  - Retrieval Success: 85.2%
  - Generation Success: 78.3%

⏱  Performance:
  - Average Latency: 1850ms
  - Median Latency: 1750ms

RETRIEVAL METRICS
--------------------------------------------------------------------------------
  recall@1: 0.6250
  recall@3: 0.7500
  recall@5: 0.8250
  mrr: 0.7100
  map: 0.6800
  ndcg@5: 0.7950
...
```

### Ablation Study

```bash
# Compare retrieval strategies
python scripts/ablation_study.py
```

**Current Implementation:**
- Configuration C: Hybrid (BM25 + Dense + RRF)

**Future Configurations:**
- Configuration A: BM25 only (lexical baseline)
- Configuration B: Dense only (semantic baseline)
- Configuration D: Hybrid + Reranker (improved precision)
- Configuration E: Hybrid + Query Expansion (improved recall)

---

## Evaluation Report Structure

### JSON Output

```json
{
  "dataset_name": "BhashaIQ Evaluation Dataset v1",
  "total_questions": 62,
  "overall_metrics": {
    "retrieval": {
      "recall@5": 0.825,
      "mrr": 0.710,
      "ndcg@5": 0.795
    },
    "generation": {
      "answer_relevance": 0.783,
      "faithfulness": 0.812,
      "citation_accuracy": 0.890
    }
  },
  "success_rates": {
    "retrieval": 0.852,
    "generation": 0.783,
    "end_to_end": 0.725
  },
  "by_language": {
    "mr": {
      "count": 28,
      "retrieval_success": 0.893,
      "generation_success": 0.821,
      "avg_recall@5": 0.857
    },
    "hi": {...},
    "en": {...}
  },
  "by_question_type": {
    "factual": {...},
    "numerical": {...},
    "unanswerable": {...}
  },
  "by_difficulty": {
    "easy": {...},
    "medium": {...},
    "hard": {...}
  },
  "individual_results": [...]
}
```

---

## Interpreting Results

### Success Criteria

**Good Performance:**
- Recall@5 > 0.80 (retrieving relevant docs)
- Answer Relevance > 0.75 (correct keywords)
- Citation Accuracy > 0.85 (proper attribution)
- End-to-End Success > 0.70

**Areas for Improvement:**
- Recall@5 < 0.60: Retrieval issues (embeddings, BM25 tuning)
- Faithfulness < 0.70: Hallucination issues (prompt engineering, verification)
- Cross-lingual < 0.50: Language detection or translation issues

### Language-Specific Performance

**Expected:**
- Marathi: Highest (most training data, native-first design)
- English: High (well-supported by models)
- Hindi: Moderate (Devanagari overlap with Marathi)
- Cross-lingual: Lower (additional complexity)

### Question Type Performance

**Expected:**
- Factual (easy): 85-95% success
- Numerical (easy-medium): 80-90% success
- Temporal (medium): 75-85% success
- Comparison (hard): 60-75% success
- Unanswerable: Should abstain (measure precision of abstention)

---

## Common Issues and Fixes

### Low Recall@K

**Symptoms:** Relevant documents not retrieved in top-K

**Diagnosis:**
```python
# Check if relevant docs exist
from src.database.models import Document
docs = db.query(Document).filter(Document.id.in_(relevant_ids)).all()

# Check embeddings
chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id.in_(relevant_ids)).all()
print(f"Chunks with embeddings: {sum(1 for c in chunks if c.embedding)}")
```

**Fixes:**
- Regenerate embeddings with correct model
- Rebuild BM25 indexes
- Adjust chunk size/overlap
- Improve language-specific preprocessing

### Low Faithfulness

**Symptoms:** Generated answers don't match retrieved contexts

**Diagnosis:**
- Review generated answers vs retrieved chunks
- Check if LLM is using context or generating from knowledge
- Verify prompt instructs to use ONLY provided evidence

**Fixes:**
- Strengthen system prompt
- Lower temperature (more deterministic)
- Add explicit context markers
- Implement stricter claim verification

### Poor Cross-lingual Performance

**Symptoms:** English query on Marathi doc fails

**Diagnosis:**
- Check language detection accuracy
- Verify multilingual embeddings are language-agnostic
- Test manual language hint

**Fixes:**
- Use better multilingual embeddings (mE5, bge-m3)
- Add query translation step
- Implement language-aware reranking

---

## Adding New Test Questions

```python
from src.evaluation.dataset import EvaluationQuestion, QuestionType
from src.language.detector import Language

new_question = EvaluationQuestion(
    id="mr_new_001",
    question="नवीन योजनेसाठी किती निधी आहे?",
    language=Language.MARATHI,
    question_type=QuestionType.NUMERICAL,
    relevant_document_ids={1, 3},  # Doc IDs
    expected_answer_keywords=["100", "कोटी", "निधी"],
    difficulty="medium",
    requires_reasoning=False,
    is_multi_hop=False,
    tags=["budget", "funding"],
    notes="Tests budget extraction from multiple docs"
)

# Add to test_dataset.py
```

---

## Benchmarking Against Baselines

### Comparison Metrics

| System | Recall@5 | MRR | nDCG@5 | Answer Rel | Latency |
|--------|----------|-----|--------|------------|---------|
| BhashaIQ (Hybrid) | 0.825 | 0.710 | 0.795 | 0.783 | 1850ms |
| BM25 Only | 0.680 | 0.615 | 0.690 | 0.750 | 850ms |
| Dense Only | 0.750 | 0.665 | 0.735 | 0.765 | 1200ms |
| + Reranker | 0.840 | 0.735 | 0.820 | 0.790 | 2200ms |

*(Example values - run actual ablation study for real numbers)*

---

## Research & Publication

This evaluation framework is designed for:

**Academic Papers:**
- Publish dataset as benchmark
- Report ablation results
- Compare with baselines
- Error analysis by category

**Technical Interviews:**
- Demonstrate systematic evaluation
- Show understanding of metrics
- Explain trade-offs
- Discuss improvements

**Production Deployment:**
- Monitor performance over time
- Regression testing
- A/B testing new models
- Quality assurance

---

## References

- **Retrieval Metrics:** [TREC Evaluation](https://trec.nist.gov/)
- **RAG Evaluation:** [RAGAS Framework](https://github.com/explodinggradients/ragas)
- **Multilingual NLP:** [IndicNLP](https://indicnlp.ai4bharat.org/)
- **Devanagari Processing:** [Indic NLP Library](https://github.com/anoopkunchukuttan/indic_nlp_library)

---

For questions or improvements to evaluation framework, see [GitHub Issues](https://github.com/tusharpawar1217/BhashaIQ/issues).
