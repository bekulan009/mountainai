from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from mysite.config import (
    SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS
)
from mysite.database.db import get_db
from mysite.database.models import User, RefreshToken
from mysite.database.schema import UserCreateSchema, UserLoginSchema

auth_router = APIRouter(prefix="/auth", tags=["Auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_password_hash(password: str) -> str:
    pwd_bytes = password[:72].encode("utf-8")
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password[:72].encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))


@auth_router.post("/register", response_model=dict)
async def register(user: UserCreateSchema, db: Session = Depends(get_db)):
    exists = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if exists:
        raise HTTPException(status_code=400, detail="Мындай username же email бар экен")

    new_user = User(
        username=user.username,
        email=user.email,
        password=get_password_hash(user.password),
        phone=user.phone,
        role=user.role,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Регистрация ийгиликтүү болду", "user_id": new_user.id}


@auth_router.post("/login", response_model=dict)
async def login(user: UserLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.username == user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(status_code=401, detail="Маалымат туура эмес")

    access_token = create_access_token({"sub": user_db.username})
    refresh_token = create_refresh_token({"sub": user_db.username})
    db.add(RefreshToken(user_id=user_db.id, token=refresh_token))
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "Bearer",
    }


@auth_router.post("/logout", response_model=dict)
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not stored:
        raise HTTPException(status_code=401, detail="Токен табылган жок")
    db.delete(stored)
    db.commit()
    return {"message": "Вышли"}


@auth_router.post("/refresh", response_model=dict)
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    stored = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not stored:
        raise HTTPException(status_code=401, detail="Токен жараксыз")
    try:
        jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Токен мөөнөтү бүттү")

    sub = stored.user.username if stored.user else str(stored.user_id)
    return {"access_token": create_access_token({"sub": sub}), "token_type": "Bearer"}
