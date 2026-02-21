from sqlalchemy.orm import Session
from typing import Optional # NEW: Import Optional for type hints
from .. import crud, models
import os
import tempfile
from datetime import datetime

def generate_vocabulary_list_file(user_id: int, db: Session) -> Optional[str]:
    """
    Generates a personalized vocabulary list as a text file for a given user,
    based on their incorrect quiz answers.

    Args:
        user_id (int): The ID of the user.
        db (Session): The database session.

    Returns:
        Optional[str]: The path to the generated text file, or None if no incorrect answers.
    """
    incorrect_answers = crud.get_user_incorrect_answers(db, user_id=user_id)

    if not incorrect_answers:
        return None

    # Use a temporary file
    temp_dir = tempfile.gettempdir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"vocabulary_list_user_{user_id}_{timestamp}.txt"
    file_path = os.path.join(temp_dir, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"Personalized Vocabulary List for User ID: {user_id}\n")
        f.write(f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 50 + "\n\n")

        for answer in incorrect_answers:
            user_word = crud.get_user_word_by_id(db, answer.user_word_id, user_id)
            quiz_question = crud.get_quiz_question(db, answer.quiz_question_id)

            if user_word and quiz_question:
                f.write(f"Word: {user_word.word}\n")
                f.write(f"  Context: {user_word.context or 'N/A'}\n")
                f.write(f"  Question: {quiz_question.question_text}\n")
                f.write(f"  Correct Answer: {quiz_question.correct_answer}\n")
                f.write(f"  Your Answer: {answer.submitted_answer} (Incorrect)\n")
                f.write("-" * 20 + "\n")
    
    return file_path
