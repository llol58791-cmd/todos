from fastapi import FastAPI
from sqlmodel import SQLModel
from database.connection import engine
from routes.events import event_router
from routes.users import user_router

app = FastAPI(title="Event Planner API")

# Create database tables on startup
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

# Include routers
app.include_router(event_router)
app.include_router(user_router)