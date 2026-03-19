from typing import Optional
from sqlmodel import Field, SQLModel

class EventBase(SQLModel):
    title: str
    description: str
    date: str  # Format: YYYY-MM-DD (or use datetime for production)

class Event(EventBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")  # Link to user (optional)

class EventUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    date: Optional[str] = None