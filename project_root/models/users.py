from typing import Optional
from sqlmodel import Field, SQLModel

class UserBase(SQLModel):
    username: str
    email: str
    password: str  # In production, hash this (e.g., with passlib or bcrypt)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

class UserSignUp(UserBase):
    pass  # For signup request body

class UserLogin(SQLModel):
    username: str
    password: str  # For login request body