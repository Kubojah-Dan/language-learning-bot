from typing import List, Tuple
from rapidfuzz import process, fuzz
import joblib
from pathlib import Path
from src.main.utils import normalize_text

MODEL_BASE_PATH = Path(__file__).parent.parent.parent / "models"
FUZZY_MATCH_THRESHOLD = 80  # Score out of 100


class Matcher:
    def __init__(self, lang: str, use_intent_classifier: bool = True):
        self.intent_classifier = None
        classifier_path = MODEL_BASE_PATH / f"intent_clf_{lang}.joblib"

        if use_intent_classifier and classifier_path.exists():
            print(f"Loading intent classifier from {classifier_path}")
            self.intent_classifier = joblib.load(classifier_path)
        elif use_intent_classifier:
            print(f"Warning: Intent classifier not found at {classifier_path}. Fuzzy matching only.")

    def match_answer(self, recognized_text: str, expected_answers: List[str], expected_intent_id: str) -> Tuple[
        bool, str]:
        """
        Matches recognized text against expected answers.
        Returns a tuple of (is_correct, best_match_string).
        """
        normalized_input = normalize_text(recognized_text)
        normalized_expected = [normalize_text(ans) for ans in expected_answers]

        if not normalized_input:
            return False, ""

        # 1. Fuzzy Matching (Primary Method)
        # Find the best match from the list of expected answers
        best_match = process.extractOne(
            normalized_input,
            normalized_expected,
            scorer=fuzz.WRatio,
            score_cutoff=FUZZY_MATCH_THRESHOLD
        )

        if best_match:
            print(f"Fuzzy match found: '{best_match[0]}' with score {best_match[1]}")
            return True, best_match[0]

        # 2. Intent Classifier (Fallback Method)
        if self.intent_classifier:
            predicted_intent = self.intent_classifier.predict([normalized_input])[0]
            print(f"Fuzzy match failed. Classifier predicted intent: '{predicted_intent}'")
            if predicted_intent == expected_intent_id:
                print("Classifier prediction matches expected intent. Counting as correct.")
                return True, recognized_text  # No specific canonical match, but intent is correct

        print("No confident match found.")
        return False, ""