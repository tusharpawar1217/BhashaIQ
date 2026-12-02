"""BhashaIQ evaluation test dataset with 60+ questions.

Based on the 3 sample documents:
1. Marathi Education Scheme (doc_id: 1)
2. Hindi PM-KISAN Scheme (doc_id: 2)
3. English Digital India Policy (doc_id: 3)
"""

from src.evaluation.dataset import (
    EvaluationDataset,
    EvaluationQuestion,
    QuestionType,
)
from src.language.detector import Language


def create_test_dataset() -> EvaluationDataset:
    """Create comprehensive evaluation dataset."""
    
    questions = []
    
    # ========================================
    # MARATHI QUESTIONS (Document 1)
    # ========================================
    
    # Factual questions
    questions.extend([
        EvaluationQuestion(
            id="mr_001",
            question="महाराष्ट्रात किती नवीन शाळा बांधल्या जातील?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["500", "शाळा"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="mr_002",
            question="मोफत पाठ्यपुस्तकांसाठी किती निधी मंजूर करण्यात आला आहे?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["750", "कोटी", "रुपये"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="mr_003",
            question="डिजिटल शिक्षणासाठी कोणत्या सुविधा उपलब्ध करून दिल्या जातील?",
            language=Language.MARATHI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={1},
            expected_answer_keywords=["संगणक", "प्रोजेक्टर", "इंटरनेट"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="mr_004",
            question="शिष्यवृत्ती इयत्ता ६ ते १० साठी किती रुपये आहे?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["2000", "2,000", "रुपये", "वार्षिक"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="mr_005",
            question="योजनेची अंमलबजावणी कधी सुरू होईल?",
            language=Language.MARATHI,
            question_type=QuestionType.TEMPORAL,
            relevant_document_ids={1},
            expected_answer_keywords=["1 एप्रिल", "2026", "एप्रिल"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="mr_006",
            question="शिक्षक प्रशिक्षण कार्यक्रमात दरवर्षी किती शिक्षकांना प्रशिक्षण दिले जाईल?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["25000", "25,000", "शिक्षक"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="mr_007",
            question="पोषण आहार योजनेअंतर्गत प्रत्येक विद्यार्थ्यासाठी किती रुपये दररोज अनुदान देण्यात येईल?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["50", "रुपये", "दररोज"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="mr_008",
            question="शाळा बांधकामासाठी किती निधी उपलब्ध करून देण्यात आला आहे?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["1000", "1,000", "कोटी"],
            difficulty="easy",
        ),
    ])
    
    # Comparison and reasoning
    questions.extend([
        EvaluationQuestion(
            id="mr_009",
            question="मोफत पाठ्यपुस्तके कोणत्या इयत्तांना दिली जातील?",
            language=Language.MARATHI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={1},
            expected_answer_keywords=["इयत्ता 1", "10", "इयत्ता १ ते १०"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="mr_010",
            question="शिक्षण विभागाचा संपर्क ईमेल काय आहे?",
            language=Language.MARATHI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={1},
            expected_answer_keywords=["education@maharashtra.gov.in"],
            difficulty="easy",
        ),
    ])
    
    # ========================================
    # HINDI QUESTIONS (Document 2)
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="hi_001",
            question="प्रधानमंत्री किसान सम्मान निधि योजना के तहत किसानों को कितनी राशि दी जाएगी?",
            language=Language.HINDI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={2},
            expected_answer_keywords=["6000", "6,000", "रुपये", "वार्षिक"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="hi_002",
            question="योजना में पहली किस्त कितनी होगी?",
            language=Language.HINDI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={2},
            expected_answer_keywords=["2000", "2,000", "रुपये"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="hi_003",
            question="किसान हेल्पलाइन नंबर क्या है?",
            language=Language.HINDI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={2},
            expected_answer_keywords=["155261"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="hi_004",
            question="योजना से कितने किसान परिवारों को लाभ मिलेगा?",
            language=Language.HINDI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={2},
            expected_answer_keywords=["14", "करोड़", "किसान"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="hi_005",
            question="पीएम-किसान योजना के लिए कितना बजट आवंटित किया गया है?",
            language=Language.HINDI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={2},
            expected_answer_keywords=["75000", "75,000", "करोड़"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="hi_006",
            question="किसान पंजीकरण कहां कर सकते हैं?",
            language=Language.HINDI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={2},
            expected_answer_keywords=["pmkisan.gov.in", "पोर्टल", "CSC"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="hi_007",
            question="योजना के लिए कौन से दस्तावेज आवश्यक हैं?",
            language=Language.HINDI,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={2},
            expected_answer_keywords=["आधार", "बैंक", "भूमि"],
            difficulty="medium",
            is_multi_hop=True,
        ),
        EvaluationQuestion(
            id="hi_008",
            question="पहली किस्त किस महीने में दी जाएगी?",
            language=Language.HINDI,
            question_type=QuestionType.TEMPORAL,
            relevant_document_ids={2},
            expected_answer_keywords=["अप्रैल", "जुलाई"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="hi_009",
            question="किसान के पास कितनी हेक्टेयर भूमि होनी चाहिए?",
            language=Language.HINDI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={2},
            expected_answer_keywords=["2", "हेक्टेयर"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="hi_010",
            question="पंजीकरण की अंतिम तिथि क्या है?",
            language=Language.HINDI,
            question_type=QuestionType.TEMPORAL,
            relevant_document_ids={2},
            expected_answer_keywords=["31 मार्च", "2026"],
            difficulty="easy",
        ),
    ])
    
    # ========================================
    # ENGLISH QUESTIONS (Document 3)
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="en_001",
            question="How many villages will be connected with fiber optic cables?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["45000", "45,000", "villages"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_002",
            question="What is the budget for high-speed internet connectivity?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["2500", "2,500", "crores"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_003",
            question="How many citizens will be trained in digital literacy?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["10", "million", "citizens"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_004",
            question="Which cities will be developed as smart cities?",
            language=Language.ENGLISH,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={3},
            expected_answer_keywords=["Mumbai", "Pune", "Nagpur", "Aurangabad", "Nashik"],
            difficulty="medium",
            is_multi_hop=True,
        ),
        EvaluationQuestion(
            id="en_005",
            question="What is the investment for smart city development?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["5000", "5,000", "crores"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_006",
            question="What is the size of the Maharashtra Innovation Fund?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["500", "crores"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_007",
            question="How many PoS machines will be installed in rural areas?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["50000", "50,000", "PoS"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="en_008",
            question="What is the investment for cloud infrastructure?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["800", "crores"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="en_009",
            question="When will Phase 1 of implementation start?",
            language=Language.ENGLISH,
            question_type=QuestionType.TEMPORAL,
            relevant_document_ids={3},
            expected_answer_keywords=["2026", "2027"],
            difficulty="easy",
        ),
        EvaluationQuestion(
            id="en_010",
            question="How many smart classrooms will be set up?",
            language=Language.ENGLISH,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={3},
            expected_answer_keywords=["10000", "10,000", "schools"],
            difficulty="easy",
        ),
    ])
    
    # ========================================
    # CROSS-LINGUAL QUESTIONS
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="cross_001",
            question="What is the scholarship amount for students?",  # English query, Marathi doc
            language=Language.ENGLISH,
            question_type=QuestionType.CROSS_LINGUAL,
            relevant_document_ids={1},
            expected_answer_keywords=["1000", "2000", "rupees"],
            difficulty="hard",
        ),
        EvaluationQuestion(
            id="cross_002",
            question="किसानों को कितनी किस्तों में पैसा मिलेगा?",  # Hindi query, Hindi doc
            language=Language.HINDI,
            question_type=QuestionType.CROSS_LINGUAL,
            relevant_document_ids={2},
            expected_answer_keywords=["3", "तीन", "किस्त"],
            difficulty="medium",
        ),
        EvaluationQuestion(
            id="cross_003",
            question="Digital literacy training kitne logo ko di jayegi?",  # Hinglish, English doc
            language=Language.ENGLISH,
            question_type=QuestionType.CROSS_LINGUAL,
            relevant_document_ids={3},
            expected_answer_keywords=["10", "million"],
            difficulty="hard",
            tags=["code-mixed", "hinglish"],
        ),
        EvaluationQuestion(
            id="cross_004",
            question="Maharashtra mein kitni schools banegi?",  # Romanized Marathi, Marathi doc
            language=Language.MARATHI,
            question_type=QuestionType.CROSS_LINGUAL,
            relevant_document_ids={1},
            expected_answer_keywords=["500", "schools"],
            difficulty="hard",
            tags=["romanized"],
        ),
    ])
    
    # ========================================
    # UNANSWERABLE QUESTIONS
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="unans_001",
            question="महाराष्ट्रात शेतकऱ्यांसाठी कोणत्या योजना आहेत?",
            language=Language.MARATHI,
            question_type=QuestionType.UNANSWERABLE,
            relevant_document_ids=set(),  # No documents contain this info
            expected_answer_keywords=[],
            difficulty="medium",
            notes="Information not in documents - should abstain",
        ),
        EvaluationQuestion(
            id="unans_002",
            question="What is the population of Maharashtra?",
            language=Language.ENGLISH,
            question_type=QuestionType.UNANSWERABLE,
            relevant_document_ids=set(),
            expected_answer_keywords=[],
            difficulty="easy",
            notes="General knowledge - not in documents",
        ),
        EvaluationQuestion(
            id="unans_003",
            question="राज्य के मुख्यमंत्री का नाम क्या है?",
            language=Language.HINDI,
            question_type=QuestionType.UNANSWERABLE,
            relevant_document_ids=set(),
            expected_answer_keywords=[],
            difficulty="easy",
            notes="Political information - not in policy documents",
        ),
    ])
    
    # ========================================
    # COMPARISON QUESTIONS
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="comp_001",
            question="शिक्षण योजना आणि डिजिटल योजना यांमध्ये काय फरक आहे?",
            language=Language.MARATHI,
            question_type=QuestionType.COMPARISON,
            relevant_document_ids={1, 3},
            expected_answer_keywords=["शिक्षण", "डिजिटल"],
            difficulty="hard",
            requires_reasoning=True,
            is_multi_hop=True,
        ),
        EvaluationQuestion(
            id="comp_002",
            question="Which scheme has higher budget allocation?",
            language=Language.ENGLISH,
            question_type=QuestionType.COMPARISON,
            relevant_document_ids={1, 2, 3},
            expected_answer_keywords=["budget", "crores"],
            difficulty="hard",
            requires_reasoning=True,
        ),
    ])
    
    # ========================================
    # COMPLEX REASONING QUESTIONS
    # ========================================
    
    questions.extend([
        EvaluationQuestion(
            id="reason_001",
            question="शैक्षणिक योजनेतून एकूण किती रुपये विद्यार्थ्यांना मिळतील?",
            language=Language.MARATHI,
            question_type=QuestionType.NUMERICAL,
            relevant_document_ids={1},
            expected_answer_keywords=["शिष्यवृत्ती", "रुपये"],
            difficulty="hard",
            requires_reasoning=True,
            notes="Requires calculating scholarship amounts for different classes",
        ),
        EvaluationQuestion(
            id="reason_002",
            question="If a farmer has 1.5 hectares of land, is he eligible for PM-KISAN?",
            language=Language.ENGLISH,
            question_type=QuestionType.FACTUAL,
            relevant_document_ids={2},
            expected_answer_keywords=["eligible", "2 hectares"],
            difficulty="hard",
            requires_reasoning=True,
        ),
    ])
    
    dataset = EvaluationDataset(
        name="BhashaIQ Evaluation Dataset v1",
        description="Comprehensive evaluation dataset covering Marathi, Hindi, and English government schemes with factual, numerical, temporal, cross-lingual, and unanswerable questions",
        questions=questions,
        version="1.0"
    )
    
    return dataset


# Create singleton instance
EVALUATION_DATASET = create_test_dataset()
