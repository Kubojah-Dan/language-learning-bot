import re
import unicodedata

def normalize_text(text: str) -> str:
    """
    Cleans and normalizes text for matching.
    - Converts to lowercase
    - Removes punctuation
    - Normalizes unicode characters
    """
    if not text:
        return ""
    # Lowercase
    text = text.lower().strip()
    # Unicode normalization
    text = unicodedata.normalize('NFKC', text)
    # Remove punctuation except for intra-word hyphens
    text = re.sub(r'[^\w\s-]', '', text)
    return text

# Note: For a more robust Japanese solution, a library like 'pykakasi' would be
# used to convert Kanji/Kana to Romaji for easier matching against simple user input.
# For this project's scope, we rely on Vosk's output and direct matching.