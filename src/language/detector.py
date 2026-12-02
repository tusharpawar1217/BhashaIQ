"""Language detection with confidence scoring."""

import re
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from src.core.logging import get_logger

logger = get_logger(__name__)


class Language(str, Enum):
    """Supported languages."""
    MARATHI = "mr"
    HINDI = "hi"
    ENGLISH = "en"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class Script(str, Enum):
    """Script types."""
    DEVANAGARI = "devanagari"
    LATIN = "latin"
    MIXED = "mixed"
    UNKNOWN = "unknown"


@dataclass
class LanguageDetectionResult:
    """Language detection result with confidence and metadata."""
    language: Language
    script: Script
    confidence: float
    is_code_mixed: bool
    detection_method: str
    alternate_languages: list[tuple[Language, float]]  # (language, confidence)


class LanguageDetector:
    """Multi-strategy language detector with script analysis."""

    # Unicode ranges for script detection
    DEVANAGARI_RANGE = (0x0900, 0x097F)
    LATIN_RANGE = (0x0041, 0x007A)

    def __init__(self):
        """Initialize language detector."""
        self._fasttext_model = None  # Lazy load
        logger.info("language_detector_initialized")

    def detect(self, text: str, hint: Optional[Language] = None) -> LanguageDetectionResult:
        """Detect language with multi-strategy approach.

        Args:
            text: Input text to analyze
            hint: Optional language hint from user

        Returns:
            Language detection result with confidence
        """
        if not text or not text.strip():
            return LanguageDetectionResult(
                language=Language.UNKNOWN,
                script=Script.UNKNOWN,
                confidence=0.0,
                is_code_mixed=False,
                detection_method="empty_input",
                alternate_languages=[]
            )

        # If user provides hint, trust it
        if hint:
            script = self._detect_script(text)
            return LanguageDetectionResult(
                language=hint,
                script=script,
                confidence=1.0,
                is_code_mixed=script == Script.MIXED,
                detection_method="user_hint",
                alternate_languages=[]
            )

        # Strategy 1: Script analysis
        script = self._detect_script(text)
        script_confidence = self._get_script_confidence(text, script)

        # Strategy 2: Heuristic patterns
        heuristic_result = self._heuristic_detection(text, script)

        # Strategy 3: FastText model (if installed)
        fasttext_result = self._fasttext_detection(text)

        # Combine strategies
        final_result = self._combine_strategies(
            text, script, script_confidence, heuristic_result, fasttext_result
        )

        logger.debug(
            "language_detected",
            language=final_result.language.value,
            confidence=final_result.confidence,
            script=final_result.script.value,
            method=final_result.detection_method
        )

        return final_result

    def _detect_script(self, text: str) -> Script:
        """Detect primary script used in text."""
        devanagari_count = 0
        latin_count = 0
        total_chars = 0

        for char in text:
            code_point = ord(char)
            if self.DEVANAGARI_RANGE[0] <= code_point <= self.DEVANAGARI_RANGE[1]:
                devanagari_count += 1
                total_chars += 1
            elif (self.LATIN_RANGE[0] <= code_point <= 0x005A) or \
                 (0x0061 <= code_point <= self.LATIN_RANGE[1]):
                if char.isalpha():  # Only count letters, not numbers/punctuation
                    latin_count += 1
                    total_chars += 1

        if total_chars == 0:
            return Script.UNKNOWN

        devanagari_ratio = devanagari_count / total_chars
        latin_ratio = latin_count / total_chars

        # Mixed if both scripts present significantly
        if devanagari_ratio > 0.2 and latin_ratio > 0.2:
            return Script.MIXED
        elif devanagari_ratio > latin_ratio:
            return Script.DEVANAGARI
        elif latin_ratio > 0.1:  # At least some latin characters
            return Script.LATIN
        else:
            return Script.UNKNOWN

    def _get_script_confidence(self, text: str, script: Script) -> float:
        """Calculate confidence in script detection."""
        if script == Script.UNKNOWN:
            return 0.0
        elif script == Script.MIXED:
            return 0.5  # Lower confidence for mixed scripts
        else:
            # Higher confidence if script is dominant
            char_count = sum(1 for c in text if c.isalpha())
            if char_count > 50:
                return 0.9
            elif char_count > 20:
                return 0.75
            else:
                return 0.6

    def _heuristic_detection(
        self, text: str, script: Script
    ) -> Optional[tuple[Language, float]]:
        """Heuristic-based language detection using patterns."""
        text_lower = text.lower()

        # Marathi-specific patterns
        marathi_markers = [
            "आहे", "आहेत", "होते", "होता", "केले", "केला",
            "मध्ये", "साठी", "पासून", "या", "त्या", "काय"
        ]

        # Hindi-specific patterns
        hindi_markers = [
            "है", "हैं", "था", "थी", "किया", "करना",
            "में", "के", "से", "यह", "वह", "क्या"
        ]

        # English patterns
        english_markers = [
            " the ", " is ", " are ", " was ", " were ",
            " of ", " to ", " from ", " this ", " that ", " what "
        ]

        marathi_score = sum(1 for marker in marathi_markers if marker in text)
        hindi_score = sum(1 for marker in hindi_markers if marker in text)
        english_score = sum(1 for marker in english_markers if marker in text_lower)

        # Script-based filtering
        if script == Script.LATIN:
            # Latin script suggests English or Romanized Marathi
            if english_score > 0:
                return (Language.ENGLISH, 0.7)
            else:
                return (Language.MARATHI, 0.5)  # Assume Romanized Marathi

        elif script == Script.DEVANAGARI:
            # Devanagari script suggests Marathi or Hindi
            if marathi_score > hindi_score:
                confidence = min(0.8, 0.5 + (marathi_score * 0.1))
                return (Language.MARATHI, confidence)
            elif hindi_score > marathi_score:
                confidence = min(0.8, 0.5 + (hindi_score * 0.1))
                return (Language.HINDI, confidence)
            else:
                # Cannot distinguish reliably
                return (Language.MARATHI, 0.4)  # Default to Marathi (Marathi-first)

        return None

    def _fasttext_detection(self, text: str) -> Optional[tuple[Language, float]]:
        """FastText-based language detection (if available)."""
        try:
            if self._fasttext_model is None:
                import fasttext
                # Lazy load model
                self._fasttext_model = fasttext.load_model("lid.176.bin")

            # Preprocess text
            text_cleaned = " ".join(text.split()[:100])  # First 100 words
            predictions = self._fasttext_model.predict(text_cleaned, k=3)

            labels, scores = predictions
            primary_lang = labels[0].replace("__label__", "")
            primary_score = float(scores[0])

            # Map fasttext labels to our enum
            lang_map = {
                "mar": Language.MARATHI,
                "hin": Language.HINDI,
                "eng": Language.ENGLISH,
            }

            if primary_lang in lang_map:
                return (lang_map[primary_lang], primary_score)

        except Exception as e:
            logger.debug("fasttext_detection_failed", error=str(e))

        return None

    def _combine_strategies(
        self,
        text: str,
        script: Script,
        script_confidence: float,
        heuristic_result: Optional[tuple[Language, float]],
        fasttext_result: Optional[tuple[Language, float]],
    ) -> LanguageDetectionResult:
        """Combine multiple detection strategies."""
        
        # Collect all predictions
        predictions: list[tuple[Language, float, str]] = []

        if heuristic_result:
            predictions.append((heuristic_result[0], heuristic_result[1], "heuristic"))

        if fasttext_result:
            predictions.append((fasttext_result[0], fasttext_result[1], "fasttext"))

        # If no predictions, use script-based fallback
        if not predictions:
            if script == Script.DEVANAGARI:
                lang = Language.MARATHI  # Marathi-first bias
                confidence = 0.4
            elif script == Script.LATIN:
                lang = Language.ENGLISH
                confidence = 0.5
            else:
                lang = Language.UNKNOWN
                confidence = 0.0

            return LanguageDetectionResult(
                language=lang,
                script=script,
                confidence=confidence,
                is_code_mixed=script == Script.MIXED,
                detection_method="script_fallback",
                alternate_languages=[]
            )

        # Vote-based combination with confidence weighting
        lang_scores: dict[Language, list[float]] = {}
        for lang, conf, method in predictions:
            if lang not in lang_scores:
                lang_scores[lang] = []
            lang_scores[lang].append(conf)

        # Calculate average confidence per language
        lang_confidences = [
            (lang, sum(scores) / len(scores))
            for lang, scores in lang_scores.items()
        ]
        lang_confidences.sort(key=lambda x: x[1], reverse=True)

        primary_lang, primary_conf = lang_confidences[0]
        alternate_languages = lang_confidences[1:3]  # Top 2 alternates

        # Determine detection method used
        methods = [m for _, _, m in predictions]
        detection_method = "+".join(sorted(set(methods)))

        # Check for code-mixing
        is_code_mixed = script == Script.MIXED or len(lang_confidences) > 1 and \
                       (lang_confidences[1][1] > 0.3)

        return LanguageDetectionResult(
            language=primary_lang,
            script=script,
            confidence=primary_conf,
            is_code_mixed=is_code_mixed,
            detection_method=detection_method,
            alternate_languages=alternate_languages
        )

    def normalize_text(self, text: str) -> str:
        """Normalize text for processing.
        
        - Unicode NFC normalization
        - Whitespace normalization
        - Remove zero-width characters
        """
        import unicodedata

        # Unicode normalization
        text = unicodedata.normalize("NFC", text)

        # Remove zero-width characters
        text = re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", text)

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)

        return text.strip()
