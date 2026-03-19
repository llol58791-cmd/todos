from fastapi import FastAPI
from database.connection import Base, engine
from routes.users import user_router
from routes.events import event_router
import uvicorn

# Создаем таблицы в базе данных
Base.metadata.create_all(bind=engine)

# Создаем приложение FastAPI
app = FastAPI(
    title="Event Planner API",
    description="API для планирования событий с использованием SQLite",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Регистрируем маршруты
app.include_router(user_router)
app.include_router(event_router)

@app.get("/")
async def root():
    """Корневая страница API"""
    return {
        "message": "Welcome to Event Planner API",
        "documentation": "/docs",
        "endpoints": {
            "users": {
                "signup": "POST /user/signup",
                "signin": "POST /user/signin",
                "get_user": "GET /user/{user_id}",
                "get_all_users": "GET /user/"
            },
            "events": {
                "get_all_events": "GET /event/",
                "get_event": "GET /event/{event_id}",
                "create_event": "POST /event/new",
                "delete_event": "DELETE /event/{event_id}",
                "delete_all_events": "DELETE /event/",
                "get_user_events": "GET /event/user/{user_id}"
            }
        }
    }

@app.get("/health")
async def health_check():
    """Проверка состояния сервиса"""
    return {
        "status": "healthy",
        "database": "SQLite",
        "tables": ["users", "events"]
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )