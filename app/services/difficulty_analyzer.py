import textstat

def calculate_readability_score(text: str) -> float:
    """
    Calculates the Flesch-Kincaid Grade Level for the given text.
    Lower scores mean easier to read.

    Args:
        text (str): The content of the article.

    Returns:
        float: The Flesch-Kincaid Grade Level. Returns 0.0 if text is empty or cannot be processed.
    """
    if not text:
        return 0.0
    try:
        # Flesch-Kincaid Grade Level is a common and intuitive readability score.
        return textstat.flesch_kincaid_grade(text)
    except Exception as e:
        print(f"Error calculating readability score: {e}")
        return 0.0

def classify_difficulty(grade_level: float) -> str:
    """
    Classifies the article difficulty based on Flesch-Kincaid Grade Level.

    Args:
        grade_level (float): The Flesch-Kincaid Grade Level of the text.

    Returns:
        str: "Beginner", "Intermediate", or "Advanced".
    """
    if grade_level <= 5.0:
        return "Beginner"
    elif grade_level <= 10.0:
        return "Intermediate"
    else:
        return "Advanced"

if __name__ == "__main__":
    # Example usage
    easy_text = "The cat sat on the mat. It was a big, fluffy cat."
    medium_text = "The efficient utilization of available resources is paramount for sustainable economic growth and societal development."
    hard_text = "Inherent in the teleological framework of the post-structuralist paradigm is a nuanced deconstruction of hegemonic discursive formations."

    easy_score = calculate_readability_score(easy_text)
    medium_score = calculate_readability_score(medium_text)
    hard_score = calculate_readability_score(hard_text)

    print(f"Easy text Flesch-Kincaid Grade Level: {easy_score} -> Difficulty: {classify_difficulty(easy_score)}")
    print(f"Medium text Flesch-Kincaid Grade Level: {medium_score} -> Difficulty: {classify_difficulty(medium_score)}")
    print(f"Hard text Flesch-Kincaid Grade Level: {hard_score} -> Difficulty: {classify_difficulty(hard_score)}")