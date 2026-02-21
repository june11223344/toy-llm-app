import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import string

# Download NLTK data if not already downloaded
try:
    stopwords.words('english')
except LookupError:
    nltk.download('stopwords')
try:
    word_tokenize("test")

except LookupError:
    nltk.download('punkt')

def extract_unknown_words(text: str, known_words: set[str]) -> list[str]:
    """
    Extracts unique words from the text that are not in the known_words set.
    Filters out stop words and non-alphabetic tokens.

    Args:
        text (str): The content of the article.
        known_words (set[str]): A set of words the user already knows (lowercase).

    Returns:
        list[str]: A sorted list of unique unknown words (lowercase).
    """
    if not text:
        return []

    # Tokenize the text
    words = word_tokenize(text)

    # Get English stop words
    stop_words = set(stopwords.words('english'))

    # Process words
    unknown_words = set()
    for word in words:
        # Convert to lowercase
        word_lower = word.lower()

        # Remove punctuation
        word_cleaned = word_lower.strip(string.punctuation)

        # Filter out non-alphabetic tokens and stop words
        if word_cleaned.isalpha() and word_cleaned not in stop_words and word_cleaned not in known_words:
            unknown_words.add(word_cleaned)
            
    return sorted(list(unknown_words))
