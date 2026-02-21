from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
import json # NEW import
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String, default="user")

    words = relationship("UserWord", back_populates="owner")
    answers = relationship("UserAnswer", back_populates="user") # NEW relationship

class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String)
    content = Column(String)
    url = Column(String, unique=True, index=True)
    image_url = Column(String, nullable=True)
    published_at = Column(String)
    source_id = Column(String)
    source_name = Column(String)
    category = Column(String, index=True)
    language = Column(String, index=True)
    difficulty_level = Column(String, index=True, nullable=True) # New column

class UserWord(Base):
    __tablename__ = "user_words"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    known = Column(Boolean, default=False)
    # Store the URL of the article where the word was found for context
    source_article_url = Column(String, nullable=True) 
    # Store the sentence/phrase where the word was found for context
    context = Column(String, nullable=True)

    owner = relationship("User", back_populates="words")
    quiz_questions = relationship("QuizQuestion", back_populates="user_word") # NEW relationship
    user_answers = relationship("UserAnswer", back_populates="user_word") # NEW relationship

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    user_word_id = Column(Integer, ForeignKey("user_words.id"))
    question_text = Column(String)
    correct_answer = Column(String)
    question_type = Column(String) # e.g., "definition", "sentence_completion", "multiple_choice"
    options = Column(String, nullable=True) # Stored as JSON string for multiple choice

    user_word = relationship("UserWord", back_populates="quiz_questions")
    user_answers = relationship("UserAnswer", back_populates="quiz_question") # NEW relationship

    # Helper to get options as a list/dict
    @property
    def parsed_options(self):
        if self.options:
            return json.loads(self.options)
        return None

class UserAnswer(Base):
    __tablename__ = "user_answers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quiz_question_id = Column(Integer, ForeignKey("quiz_questions.id"))
    user_word_id = Column(Integer, ForeignKey("user_words.id")) # Redundant but useful for direct query
    submitted_answer = Column(String)
    is_correct = Column(Boolean, default=False)
    answered_at = Column(DateTime, default=func.now()) # Automatically set timestamp

    user = relationship("User", back_populates="answers")
    quiz_question = relationship("QuizQuestion", back_populates="user_answers")
    user_word = relationship("UserWord", back_populates="user_answers")
