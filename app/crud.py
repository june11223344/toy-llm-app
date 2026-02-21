from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError # Import for handling unique constraint errors
from typing import Optional # NEW: Import Optional for type hints

from . import models, schemas
from .hashing import get_password_hash

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user_password(db: Session, user: models.User, password: str):
    hashed_password = get_password_hash(password)
    user.hashed_password = hashed_password
    db.commit()
    db.refresh(user)
    return user

def update_user(db: Session, user: models.User, user_update: schemas.UserUpdateAdmin):
    if user_update.role is not None:
        user.role = user_update.role
    if user_update.is_active is not None:
        user.is_active = user_update.is_active
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user: models.User):
    db.delete(user)
    db.commit()
    return user

def create_news_article(db: Session, article: schemas.NewsArticleCreate):
    db_article = models.NewsArticle(
        title=article.title,
        description=article.description,
        content=article.content,
        url=article.url,
        image_url=article.image_url,
        published_at=article.published_at,
        source_id=article.source_id,
        source_name=article.source_name,
        category=article.category,
        language=article.language,
        difficulty_level=article.difficulty_level
    )
    try:
        db.add(db_article)
        db.commit()
        db.refresh(db_article)
        return db_article
    except IntegrityError:
        db.rollback()
        # Optionally, fetch the existing article if the URL is a unique constraint
        existing_article = db.query(models.NewsArticle).filter(models.NewsArticle.url == article.url).first()
        if existing_article:
            return existing_article # Return existing article if URL is duplicated
        return None # Or raise a specific error indicating duplication

def get_news_articles(db: Session, skip: int = 0, limit: int = 100,
                      category: str = None, language: str = None,
                      difficulty_level: str = None): # NEW: Add difficulty_level parameter
    query = db.query(models.NewsArticle)
    if category:
        query = query.filter(models.NewsArticle.category == category)
    if language:
        query = query.filter(models.NewsArticle.language == language)
    if difficulty_level: # NEW: Filter by difficulty_level
        query = query.filter(models.NewsArticle.difficulty_level == difficulty_level)
    return query.offset(skip).limit(limit).all()

def get_news_article_by_url(db: Session, url: str):
    return db.query(models.NewsArticle).filter(models.NewsArticle.url == url).first()

# UserWord CRUD operations
def create_user_word(db: Session, word: schemas.UserWordCreate, user_id: int):
    # Check for existing word with the same user_id and word text
    existing_word = db.query(models.UserWord).filter(
        models.UserWord.user_id == user_id,
        models.UserWord.word == word.word
    ).first()

    if existing_word:
        # If the word already exists for the user, return the existing one
        # This prevents duplicate entries for the same word, assuming context might vary
        return existing_word

    db_user_word = models.UserWord(
        **word.dict(),  # Unpack UserWordCreate fields
        user_id=user_id
    )
    db.add(db_user_word)
    db.commit()
    db.refresh(db_user_word)
    return db_user_word

def get_user_words(db: Session, user_id: int, skip: int = 0, limit: int = 100, known: bool = None):
    query = db.query(models.UserWord).filter(models.UserWord.user_id == user_id)
    if known is not None:
        query = query.filter(models.UserWord.known == known)
    return query.offset(skip).limit(limit).all()

def get_user_word_by_id(db: Session, word_id: int, user_id: int):
    return db.query(models.UserWord).filter(
        models.UserWord.id == word_id,
        models.UserWord.user_id == user_id
    ).first()

def mark_word_as_known(db: Session, word_id: int, user_id: int, known: bool = True):
    db_word = get_user_word_by_id(db, word_id, user_id)
    if db_word:
        db_word.known = known
        db.commit()
        db.refresh(db_word)
    return db_word

def delete_user_word(db: Session, word_id: int, user_id: int):
    db_word = get_user_word_by_id(db, word_id, user_id)
    if db_word:
        db.delete(db_word)
        db.commit()
    return db_word

# QuizQuestion CRUD operations
def create_quiz_question(db: Session, question: schemas.QuizQuestionCreate):
    db_question = models.QuizQuestion(
        **question.dict()
    )
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

def get_quiz_question(db: Session, question_id: int):
    return db.query(models.QuizQuestion).filter(models.QuizQuestion.id == question_id).first()

def get_quiz_questions_for_word(db: Session, user_word_id: int):
    return db.query(models.QuizQuestion).filter(models.QuizQuestion.user_word_id == user_word_id).all()

def delete_quiz_question(db: Session, question_id: int):
    db_question = db.query(models.QuizQuestion).filter(models.QuizQuestion.id == question_id).first()
    if db_question:
        db.delete(db_question)
        db.commit()
    return db_question

# UserAnswer CRUD operations
def create_user_answer(db: Session, answer: schemas.UserAnswerCreate, user_id: int):
    db_answer = models.UserAnswer(
        **answer.dict(),
        user_id=user_id
    )
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer

def get_user_answer(db: Session, answer_id: int, user_id: int):
    return db.query(models.UserAnswer).filter(
        models.UserAnswer.id == answer_id,
        models.UserAnswer.user_id == user_id
    ).first()

def get_user_answers_for_question(db: Session, quiz_question_id: int, user_id: int):
    return db.query(models.UserAnswer).filter(
        models.UserAnswer.quiz_question_id == quiz_question_id,
        models.UserAnswer.user_id == user_id
    ).all()

def get_user_incorrect_answers(db: Session, user_id: int, user_word_id: Optional[int] = None):
    query = db.query(models.UserAnswer).filter(
        models.UserAnswer.user_id == user_id,
        models.UserAnswer.is_correct == False
    )
    if user_word_id:
        query = query.filter(models.UserAnswer.user_word_id == user_word_id)
    return query.all()
