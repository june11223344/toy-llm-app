from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.security import RoleChecker
from app import schemas, crud
from app.database import get_db

router = APIRouter()
allow_admin = RoleChecker(["admin"])

@router.get("/admin-only-resource", dependencies=[Depends(allow_admin)])
async def get_admin_resource(current_user: schemas.User = Depends(allow_admin)):
    return {"message": f"This is an admin-only resource, accessed by {current_user.email} (Role: {current_user.role})"}

@router.get("/users/", response_model=List[schemas.User], dependencies=[Depends(allow_admin)])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users

@router.get("/users/{user_id}", response_model=schemas.User, dependencies=[Depends(allow_admin)])
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.put("/users/{user_id}", response_model=schemas.User, dependencies=[Depends(allow_admin)])
def update_user_by_admin(user_id: int, user_update: schemas.UserUpdateAdmin, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.update_user(db=db, user=db_user, user_update=user_update)

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(allow_admin)])
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    crud.delete_user(db=db, user=db_user)
    return