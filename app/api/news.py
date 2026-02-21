from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Set

from .. import crud, schemas, models
from ..database import get_db
from ..services.news_scraper import fetch_economy_news
from ..services.difficulty_analyzer import calculate_readability_score, classify_difficulty
from ..services.word_extractor import extract_unknown_words # NEW import
from ..dependencies import get_current_user # NEW import
import os

router = APIRouter()

@router.post("/fetch_economy_news/", response_model=List[schemas.NewsArticle])
async def trigger_fetch_economy_news(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) # NEW: Add current_user dependency
):
    """
    Triggers the fetching of English economy news from NewsData.io and saves it to the database.
    It also extracts unknown words for the current user from the fetched articles.
    """
    api_key = os.getenv("NEWSDATA_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="NewsData.io API key not configured. Please set the NEWSDATA_API_KEY environment variable."
        )

    print("Attempting to fetch economy news...")
    news_data = fetch_economy_news(api_key=api_key, language="en", category="business")
    print(f"Finished fetching news. Results: {len(news_data.get('results', [])) if news_data else 0} articles.")

    if "error" in news_data:
        print(f"Error from NewsData.io: {news_data['error']}. Details: {news_data.get('details', 'No additional details.')}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching news from NewsData.io: {news_data['error']}. Details: {news_data.get('details', 'No additional details.')}"
        )
    
    if not news_data or not news_data.get("results"):
        print("No news articles received or 'results' key is missing.")
        return []

    # Get the current user's known words for extraction
    user_known_words_db = crud.get_user_words(db, user_id=current_user.id, known=True)
    user_known_words_set: Set[str] = {word.word.lower() for word in user_known_words_db}
    
    created_articles = []
    for article_data in news_data["results"]:
        article_url = article_data.get("link")
        if not article_url:
            print(f"Skipping article due to missing URL: {article_data.get('title', 'Untitled')}")
            continue

        existing_article = crud.get_news_article_by_url(db, article_url)
        if existing_article:
            print(f"Article already exists, skipping: {article_data.get('title', 'Untitled')}")
            # If the article already exists, we might still want to extract words for the current user
            # from its content if it hasn't been done before or if the user's known words changed.
            # For simplicity, we'll process known/unknown words even for existing articles.
            content_to_extract = existing_article.content or article_data.get("content", "")
        else:
            content_to_extract = article_data.get("content", "")

        # Calculate difficulty level before creating the article
        readability_score = calculate_readability_score(content_to_extract)
        difficulty_level = classify_difficulty(readability_score)
        print(f"Article: '{article_data.get('title', 'Untitled')}', Readability Score: {readability_score}, Difficulty: {difficulty_level}")
        
        news_article_create = schemas.NewsArticleCreate(
            title=article_data.get("title", "No Title"),
            description=article_data.get("description"),
            content=article_data.get("content"),
            url=article_url,
            image_url=article_data.get("image_url"),
            published_at=article_data.get("pubDate", "Unknown Date"),
            source_id=article_data.get("source_id"),
            source_name=article_data.get("source_name"),
            category="business",
            language="en",
            difficulty_level=difficulty_level
        )
        
        created_article = crud.create_news_article(db=db, article=news_article_create)
        if created_article:
            created_articles.append(created_article)
            
            # NEW: Extract and save unknown words for the current user
            unknown_words_found = extract_unknown_words(content_to_extract, user_known_words_set)
            print(f"Found {len(unknown_words_found)} unknown words for user {current_user.id} in article '{created_article.title}': {unknown_words_found}")

            for unknown_word_text in unknown_words_found:
                # Store word with context (first sentence where it appears, up to a limit)
                # This is a simplified context extraction.
                context_sentence = ""
                if content_to_extract:
                    sentences = content_to_extract.split('.')
                    for sentence in sentences:
                        if unknown_word_text in sentence.lower():
                            context_sentence = sentence.strip()[:255] # Limit context length
                            break
                            
                user_word_create = schemas.UserWordCreate(
                    word=unknown_word_text,
                    known=False,
                    source_article_url=created_article.url,
                    context=context_sentence
                )
                crud.create_user_word(db=db, word=user_word_create, user_id=current_user.id)
    
    return created_articles

@router.get("/economy_news/", response_model=List[schemas.NewsArticle])
def read_economy_news(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieves stored English economy news articles.
    """
    news_articles = crud.get_news_articles(db, skip=skip, limit=limit, category="business", language="en")
    return news_articles

# NEW ENDPOINT: Filter news by difficulty level
@router.get("/economy_news_by_difficulty/", response_model=List[schemas.NewsArticle])
def read_economy_news_by_difficulty(
    difficulty: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Retrieves stored English economy news articles filtered by difficulty level.
    Difficulty levels can be 'Beginner', 'Intermediate', or 'Advanced'.
    """
    # Validate difficulty parameter to prevent invalid inputs
    valid_difficulties = ["Beginner", "Intermediate", "Advanced"]
    if difficulty not in valid_difficulties:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid difficulty level. Must be one of {', '.join(valid_difficulties)}."
        )
    
    news_articles = crud.get_news_articles(
        db,
        skip=skip,
        limit=limit,
        category="business",
        language="en",
        difficulty_level=difficulty
    )
    return news_articles