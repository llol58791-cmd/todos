from fastapi import APIRouter, HTTPException, status, Depends, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from database.connection import get_db
from models.event import Event as EventModel
from models.user import User
from datetime import datetime

# Создаем маршрутизатор
event_router = APIRouter(
    prefix="/event",
    tags=["Events"]
)

# Pydantic модели
class Event(BaseModel):
    id: int = Field(..., example=1)
    title: str = Field(..., example="FastAPI Book Launch")
    image: str = Field(..., example="https://linktomyimage.com/image.png")
    description: str = Field(
        ..., 
        example="We will be discussing the contents of the FastAPI book in this event."
    )
    tags: List[str] = Field(..., example=["python", "fastapi", "book", "launch"])
    location: str = Field(..., example="Google Meet")
    user_id: Optional[int] = Field(None, example=1)
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "FastAPI Book Launch",
                "image": "https://linktomyimage.com/image.png",
                "description": "We will be discussing the contents of the FastAPI book in this event.",
                "tags": ["python", "fastapi", "book", "launch"],
                "location": "Google Meet",
                "user_id": 1,
                "created_at": "2024-01-01T12:00:00"
            }
        }

class EventCreate(BaseModel):
    title: str = Field(..., example="FastAPI Book Launch")
    image: str = Field(..., example="https://linktomyimage.com/image.png")
    description: str = Field(
        ..., 
        example="We will be discussing the contents of the FastAPI book in this event."
    )
    tags: List[str] = Field(..., example=["python", "fastapi", "book", "launch"])
    location: str = Field(..., example="Google Meet")
    user_id: Optional[int] = Field(None, example=1)

# Роуты
@event_router.get("/", response_model=List[Event])
async def retrieve_all_events(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получение всех событий"""
    
    events = db.query(EventModel).offset(skip).limit(limit).all()
    
    # Преобразуем строку тегов обратно в список
    for event in events:
        if event.tags:
            event.tags = event.tags.split(",")
        else:
            event.tags = []
    
    return events

@event_router.get("/{event_id}", response_model=Event)
async def retrieve_event(event_id: int, db: Session = Depends(get_db)):
    """Получение события по ID"""
    
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event with supplied ID does not exist"
        )
    
    # Преобразуем строку тегов обратно в список
    if event.tags:
        event.tags = event.tags.split(",")
    else:
        event.tags = []
    
    return event

@event_router.post("/new", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_event(body: EventCreate = Body(...), db: Session = Depends(get_db)) -> dict:
    """Создание нового события"""
    
    # Если указан user_id, проверяем существование пользователя
    if body.user_id:
        user = db.query(User).filter(User.id == body.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User with supplied ID does not exist"
            )
    
    # Преобразуем список тегов в строку
    tags_str = ",".join(body.tags)
    
    # Создаем новое событие
    new_event = EventModel(
        title=body.title,
        image=body.image,
        description=body.description,
        tags=tags_str,
        location=body.location,
        user_id=body.user_id
    )
    
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    
    return {
        "message": "Event created successfully",
        "event_id": new_event.id
    }

@event_router.delete("/{event_id}")
async def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Удаление события"""
    
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event with supplied ID does not exist"
        )
    
    db.delete(event)
    db.commit()
    
    return {"message": "Event deleted successfully"}

@event_router.delete("/")
async def delete_all_events(db: Session = Depends(get_db)):
    """Удаление всех событий"""
    
    try:
        db.query(EventModel).delete()
        db.commit()
        return {"message": "All events deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting events: {str(e)}"
        )

@event_router.get("/user/{user_id}", response_model=List[Event])
async def get_user_events(user_id: int, db: Session = Depends(get_db)):
    """Получение всех событий пользователя"""
    
    # Проверяем существование пользователя
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with supplied ID does not exist"
        )
    
    events = db.query(EventModel).filter(EventModel.user_id == user_id).all()
    
    # Преобразуем строку тегов обратно в список
    for event in events:
        if event.tags:
            event.tags = event.tags.split(",")
        else:
            event.tags = []
    
    return events