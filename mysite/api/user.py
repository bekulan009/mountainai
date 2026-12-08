from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import User
from mysite.database.schema import UserSchema
from mysite.api.crud_helpers import get_or_404, delete_item

user_router = APIRouter(prefix="/user", tags=["User"])


@user_router.get("/", response_model=List[UserSchema])
async def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@user_router.get("/{user_id}", response_model=UserSchema)
async def detail_user(user_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, User, user_id, "User")


@user_router.delete("/{user_id}", response_model=dict)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    return delete_item(db, User, user_id, "User")
