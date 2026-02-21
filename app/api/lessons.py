from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.services.gemini import explain
from app.lessons.spanish import LESSONS # Import LESSONS
from app.security import get_current_user
from app import schemas

# Helper function to find a lesson
def get_lesson_by_id(lesson_id: int):
    for lesson in LESSONS:
        if lesson["id"] == lesson_id:
            return lesson
    return None

router = APIRouter()

class QuizAnswer(BaseModel):
    answer: str

@router.get("/lessons")
def get_lessons_list(user: schemas.User = Depends(get_current_user)):
    # Return a list of lessons with just their id and title
    return [{"id": lesson["id"], "title": lesson["title"]} for lesson in LESSONS]

@router.get("/lesson/{lesson_id}")
def get_lesson(lesson_id: int, user: schemas.User = Depends(get_current_user)):
    lesson = get_lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    # Return the lesson content and the quiz question
    return {"content": lesson["content"], "quiz_question": lesson["quiz"]["question"]}

@router.post("/lesson/{lesson_id}/quiz")
def check_quiz(lesson_id: int, payload: QuizAnswer, user: schemas.User = Depends(get_current_user)):
    lesson = get_lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    user_answer = payload.answer
    correct_answer = lesson["quiz"]["answer"]

    is_correct = user_answer.lower() == correct_answer.lower()

    if not is_correct:
        explanation = explain(
            user_answer,
            correct_answer,
            lesson["quiz"]["question"],
            lesson["title"]
        )
    else:
        explanation = "Correct."

    return {
        "correct": is_correct,
        "explanation": explanation
    }

