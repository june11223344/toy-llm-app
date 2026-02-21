from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Any # Added Any for options that can be dict/list

# Defines the data structures for creating and reading user information.

class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str

class UserUpdateAdmin(BaseModel):
    role: str | None = None
    is_active: bool | None = None

# News Article Schemas
class NewsArticleBase(BaseModel):
    title: str
    description: str | None = None
    content: str | None = None
    url: str
    image_url: str | None = None
    published_at: str # Keep as string for now, matching DB model
    source_id: str | None = None
    source_name: str | None = None
    category: str
    language: str
    difficulty_level: str | None = None # NEW: Add difficulty level

class NewsArticleCreate(NewsArticleBase):
    pass

class NewsArticle(NewsArticleBase):
    id: int
    difficulty_level: str | None = None # NEW: Add difficulty level

    class Config:
        orm_mode = True

# User Word Schemas
class UserWordBase(BaseModel):
    word: str
    known: bool = False
    source_article_url: Optional[str] = None
    context: Optional[str] = None

class UserWordCreate(UserWordBase):
    pass

# Forward declarations for QuizQuestion and UserAnswer
class QuizQuestion(BaseModel):
    class Config:
        orm_mode = True

class UserAnswer(BaseModel):
    class Config:
        orm_mode = True

class UserWord(UserWordBase):
    id: int
    user_id: int
    quiz_questions: List["QuizQuestion"] = [] # NEW: Add relationship to QuizQuestion
    user_answers: List["UserAnswer"] = [] # NEW: Add relationship to UserAnswer

    class Config:
        orm_mode = True

# QuizQuestion Schemas
class QuizQuestionBase(BaseModel):
    user_word_id: int
    question_text: str
    correct_answer: str
    question_type: str # e.g., "definition", "sentence_completion", "multiple_choice"
    options: Optional[str] = None # Stored as JSON string

class QuizQuestionCreate(QuizQuestionBase):
    pass

class QuizQuestion(QuizQuestionBase):
    id: int
    user_answers: List["UserAnswer"] = [] # NEW: Add relationship to UserAnswer

    class Config:
        orm_mode = True

# UserAnswer Schemas
class UserAnswerBase(BaseModel):
    quiz_question_id: int
    user_word_id: int
    submitted_answer: str
    is_correct: bool = False

class UserAnswerCreate(UserAnswerBase):
    pass

class UserAnswer(UserAnswerBase):
    id: int
    user_id: int
    answered_at: datetime # Use datetime type

    class Config:
        orm_mode = True

class User(UserBase):
    id: int
    is_active: bool = True
    role: str = "user"
    words: List[UserWord] = []
    answers: List[UserAnswer] = [] # NEW: Add relationship to UserAnswer

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: str | None = None


class UserUpdate(BaseModel):
    password: str
