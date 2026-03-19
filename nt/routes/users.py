from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from database.connection import get_db
from models.user import User
from utils import get_password_hash, verify_password
from datetime import datetime

# Создаем маршрутизатор
user_router = APIRouter(
    prefix="/user",
    tags=["User"]
)

# Pydantic модели
class NewUser(BaseModel):
    email: EmailStr = Field(..., example="user@example.com")
    password: str = Field(..., min_length=6, example="password123")
    username: str = Field(..., example="johndoe")
    events: List = Field(default=[])
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "fastapi@packt.com",
                "password": "strong!!!",
                "username": "FastPackt",
                "events": []
            }
        }

class UserSignIn(BaseModel):
    email: EmailStr = Field(..., example="user@example.com")
    password: str = Field(..., example="password123")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "fastapi@packt.com",
                "password": "strong!!!"
            }
        }

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Роуты
@user_router.post("/signup", response_model=dict, status_code=status.HTTP_201_CREATED)
async def sign_new_user(data: NewUser, db: Session = Depends(get_db)) -> dict:
    """Регистрация нового пользователя"""
    
    # Проверяем, существует ли пользователь с таким email
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with supplied email already exists"
        )
    
    # Проверяем, существует ли пользователь с таким username
    existing_username = db.query(User).filter(User.username == data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with supplied username already exists"
        )
    
    # Хешируем пароль
    hashed_password = get_password_hash(data.password)
    
    # Создаем нового пользователя
    new_user = User(
        email=data.email,
        username=data.username,
        password_hash=hashed_password
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "User successfully registered!",
        "user_id": new_user.id
    }

@user_router.post("/signin", response_model=dict)
async def sign_user_in(data: UserSignIn, db: Session = Depends(get_db)) -> dict:
    """Вход пользователя"""
    
    # Ищем пользователя по email
    user = db.query(User).filter(User.email == data.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email does not exist"
        )
    
    # Проверяем пароль
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong credentials passed"
        )
    
    return {
        "message": "User signed in successfully",
        "user_id": user.id,
        "username": user.username
    }

@user_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Получение информации о пользователе"""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user

@user_router.get("/", response_model=list[UserResponse])
async def get_all_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получение списка всех пользователей"""
    
    users = db.query(User).offset(skip).limit(limit).all()
    return users