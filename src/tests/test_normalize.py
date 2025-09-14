from src.main.utils import normalize_text

def test_normalize_lowercase():
    assert normalize_text("Hello World") == "hello world"

def test_normalize_punctuation():
    assert normalize_text("Hallo, Welt!") == "hallo welt"

def test_normalize_unicode():
    # Test with German umlaut
    assert normalize_text("schön") == "schön"

def test_normalize_japanese():
    # Test full-width characters to half-width
    assert normalize_text("ＨＥＬＬＯ") == "hello"
    assert normalize_text("こんにちは") == "こんにちは"

def test_normalize_empty_string():
    assert normalize_text("") == ""
    assert normalize_text(None) == ""