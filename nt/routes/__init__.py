# Экспортируем маршрутизаторы
from .users import user_router
from .events import event_router

__all__ = ["user_router", "event_router"]