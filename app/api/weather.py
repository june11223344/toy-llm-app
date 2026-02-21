from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..database import get_db
from ..dependencies import get_current_user
from .. import models
from ..services.weather_service import get_current_weather
from ..services.weather_vocabulary_generator import generate_weather_vocabulary
import os

router = APIRouter()

@router.get("/learning_content/", response_model=List[Dict[str, str]])
def get_weather_learning_content(
    city: str = "Seoul", # Default city, can be changed by user
    db: Session = Depends(get_db), # Not directly used but kept for consistency if needed later
    current_user: models.User = Depends(get_current_user) # Authenticated user is required
):
    """
    Generates learning content (vocabulary and expressions) related to today's weather
    for a specified city.
    """
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OpenWeatherMap API key not configured. Please set the WEATHER_API_KEY environment variable."
        )

    weather_data = get_current_weather(city=city, api_key=api_key)

    if not weather_data or not weather_data.get("description"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not retrieve weather description for {city}. Please check the city name or API key."
        )
    
    weather_description = weather_data["description"]
    learning_content = generate_weather_vocabulary(weather_description=weather_description)
    
    if not learning_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No specific learning content found for weather: {weather_description}."
        )
        
    return learning_content
