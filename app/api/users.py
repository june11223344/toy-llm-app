from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse # NEW import
from sqlalchemy.orm import Session
from typing import List, Optional
import random # NEW import
import os # NEW import
import re # NEW import

from .. import crud, schemas, models
from ..database import get_db
from ..dependencies import get_current_user
from ..services.vocabulary_generator import generate_vocabulary_list_file # NEW import

router = APIRouter()

@router.get("/me/words/", response_model=List[schemas.UserWord])
def read_user_words(
    skip: int = 0,
    limit: int = 100,
    known: bool = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieve words associated with the current authenticated user.
    Optionally filter by 'known' status (True/False).
    """
    words = crud.get_user_words(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        known=known
    )
    return words

@router.get("/me/quiz/next_question/", response_model=schemas.QuizQuestion)
def get_next_quiz_question(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves the next quiz question for the current user based on their unknown words.
    If no questions exist for an unknown word, a basic definition question is generated.
    """
    unknown_words = crud.get_user_words(db, user_id=current_user.id, known=False)
    
    if not unknown_words:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No unknown words to quiz.")

    # Select a random unknown word
    target_word = random.choice(unknown_words)

    # Check for existing questions for this word
    existing_questions = crud.get_quiz_questions_for_word(db, user_word_id=target_word.id)

    if existing_questions:
        # Return a random existing question
        return random.choice(existing_questions)
    else:
        # Generate a new question
        correct_answer = target_word.word # The word itself is always the correct answer

        if target_word.context:
            # Create a fill-in-the-blank question
            # Replace the word in context with a mask
            masked_context = target_word.context
            # Use regex for case-insensitive replacement of whole words
            import re
            pattern = r'\b' + re.escape(target_word.word) + r'\b'
            masked_context = re.sub(pattern, "_______", masked_context, flags=re.IGNORECASE)

            question_text = f"Fill in the blank: {masked_context}"
            question_type = "fill_in_the_blank"
        else:
            # Fallback to a basic definition question if no context
            question_text = f"What is the meaning of '{target_word.word}'?"
            question_type = "definition"

        quiz_question_create = schemas.QuizQuestionCreate(
            user_word_id=target_word.id,
            question_text=question_text,
            correct_answer=correct_answer,
            question_type=question_type,
            options=None # No options for these basic types
        )
        new_question = crud.create_quiz_question(db=db, question=quiz_question_create)
        return new_question

@router.post("/me/quiz/answer/", response_model=schemas.UserAnswer)
def post_quiz_answer(
    answer_data: schemas.UserAnswerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Submits a user's answer to a quiz question and records the result.
    Compares submitted answer with the correct answer from the question.
    """
    quiz_question = crud.get_quiz_question(db, question_id=answer_data.quiz_question_id)
    if not quiz_question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz question not found.")

    # Ensure the question belongs to a word the user is learning
    if quiz_question.user_word.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Question does not belong to the current user.")

    is_correct = (answer_data.submitted_answer.lower().strip() == quiz_question.correct_answer.lower().strip())

    user_answer_create = schemas.UserAnswerCreate(
        quiz_question_id=answer_data.quiz_question_id,
        user_word_id=quiz_question.user_word_id,
        submitted_answer=answer_data.submitted_answer,
        is_correct=is_correct
    )
    recorded_answer = crud.create_user_answer(db=db, answer=user_answer_create, user_id=current_user.id)

    # Future enhancement: Update UserWord.known status based on multiple correct answers
    # For now, just record the answer.

    return recorded_answer

@router.get("/me/vocabulary_list/download", response_class=FileResponse)
async def download_vocabulary_list(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Generates and returns a personalized vocabulary list (text file)
    based on the current user's incorrect quiz answers.
    """
    file_path = generate_vocabulary_list_file(user_id=current_user.id, db=db)

    if not file_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No incorrect answers found to generate a vocabulary list.")
    
    file_name = os.path.basename(file_path)
    return FileResponse(path=file_path, filename=file_name, media_type="text/plain")
