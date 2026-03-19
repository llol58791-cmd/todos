from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database.connection import engine
from models.events import Event, EventUpdate

event_router = APIRouter(prefix="/events", tags=["Events"])

def get_session():
    with Session(engine) as session:
        yield session

@event_router.post("")
async def create_event(event: Event, session: Session = Depends(get_session)):
    session.add(event)
    session.commit()
    session.refresh(event)
    return event

@event_router.get("")
async def read_events(session: Session = Depends(get_session)):
    statement = select(Event)
    results = session.exec(statement).all()
    return results

@event_router.get("/{event_id}")
async def read_event(event_id: int, session: Session = Depends(get_session)):
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@event_router.patch("/{event_id}")
async def update_event(event_id: int, event_update: EventUpdate, session: Session = Depends(get_session)):
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    event_data = event_update.dict(exclude_unset=True)
    for key, value in event_data.items():
        setattr(event, key, value)
    session.add(event)
    session.commit()
    session.refresh(event)
    return event

@event_router.delete("/{event_id}")
async def delete_event(event_id: int, session: Session = Depends(get_session)):
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    session.delete(event)
    session.commit()
    return {"message": "Event deleted successfully"}