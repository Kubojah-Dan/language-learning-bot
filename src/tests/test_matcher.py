import pytest
from src.main.matcher import Matcher

# Mock matcher since we don't have a trained model for tests
@pytest.fixture
def german_matcher():
    return Matcher(lang='de', use_intent_classifier=False)

def test_exact_match(german_matcher):
    is_correct, _ = german_matcher.match_answer("hallo", ["hallo", "guten tag"], "greetings_01")
    assert is_correct

def test_fuzzy_match_close(german_matcher):
    is_correct, _ = german_matcher.match_answer("halo", ["hallo", "guten tag"], "greetings_01")
    assert is_correct

def test_fuzzy_match_fail(german_matcher):
    is_correct, _ = german_matcher.match_answer("goodbye", ["hallo", "guten tag"], "greetings_01")
    assert not is_correct

def test_normalization_in_match(german_matcher):
    is_correct, _ = german_matcher.match_answer("  Hallo! ", ["hallo"], "greetings_01")
    assert is_correct

def test_empty_input(german_matcher):
    is_correct, _ = german_matcher.match_answer("", ["hallo"], "greetings_01")
    assert not is_correct