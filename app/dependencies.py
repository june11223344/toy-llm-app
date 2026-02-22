from fastapi import Depends
from sqlalchemy.orm import Session
from .database import get_db
from .security import get_current_user, oauth2_scheme

# This file serves as a central place for FastAPI dependencies.
# It re-exports dependencies from other modules for convenience.
