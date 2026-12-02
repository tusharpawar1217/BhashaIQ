"""Evaluation dataset structure and management."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Set

from src.language.detector import Language


class QuestionType(str, Enum):
    """Types of evaluation questions."""
    FACTUAL = "factual"  # Specific fact extraction
    NUMERICAL = "numerical"  # Numerical value extraction
    TEMPORAL = "temporal"  # Date/time related
    COMPARISON = "comparison"  # Compare multiple documents
    UNANSWERABLE = "unanswerable"  # No answer in documents
    CROSS_LINGUAL = "cross_lingual"  # Query and doc in different languages


@dataclass
class EvaluationQuestion:
    """Single evaluation question with ground truth."""
    
    # Question metadata
    id: str
    question: str
    language: Language
    question_type: QuestionType
    
    # Ground truth
    relevant_document_ids: Set[int]  # Documents that should be retrieved
    expected_answer_keywords: List[str]  # Keywords that should appear in answer
    expected_answer_text: Optional[str] = None  # Optional full expected answer
    
    # Additional metadata
    difficulty: str = "medium"  # easy, medium, hard
    requires_reasoning: bool = False
    is_multi_hop: bool = False  # Requires combining multiple chunks
    
    # Test metadata
    tags: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class EvaluationDataset:
    """Collection of evaluation questions."""
    
    name: str
    description: str
    questions: List[EvaluationQuestion]
    version: str = "1.0"
    
    def by_language(self, language: Language) -> List[EvaluationQuestion]:
        """Filter questions by language."""
        return [q for q in self.questions if q.language == language]
    
    def by_type(self, question_type: QuestionType) -> List[EvaluationQuestion]:
        """Filter questions by type."""
        return [q for q in self.questions if q.question_type == question_type]
    
    def by_difficulty(self, difficulty: str) -> List[EvaluationQuestion]:
        """Filter questions by difficulty."""
        return [q for q in self.questions if q.difficulty == difficulty]
    
    def cross_lingual_questions(self) -> List[EvaluationQuestion]:
        """Get cross-lingual questions."""
        return self.by_type(QuestionType.CROSS_LINGUAL)
    
    def statistics(self) -> dict:
        """Get dataset statistics."""
        return {
            "total": len(self.questions),
            "by_language": {
                lang.value: len(self.by_language(lang))
                for lang in Language
                if len(self.by_language(lang)) > 0
            },
            "by_type": {
                qtype.value: len(self.by_type(qtype))
                for qtype in QuestionType
                if len(self.by_type(qtype)) > 0
            },
            "by_difficulty": {
                diff: len(self.by_difficulty(diff))
                for diff in ["easy", "medium", "hard"]
                if len(self.by_difficulty(diff)) > 0
            },
        }
