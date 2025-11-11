"""Пакет backend для хранения данных, уведомлений и сервисов таймера."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class IDataStore(ABC):
    """
    Абстрактный интерфейс для операций хранения данных.
    Содержит методы-заглушки
    """

    @abstractmethod
    def list_tasks(self, completed: Optional[bool] = None) -> List[Dict[str, Any]]:
        """Получить список задач, опционально отфильтрованный по статусу выполнения."""
        pass

    @abstractmethod
    def add_task(self, title: str, description: str = "", est_minutes: int = 0) -> Dict[str, Any]:
        """Добавить новую задачу и вернуть её."""
        pass

    @abstractmethod
    def update_task(self, task_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Обновить задачу по ID и вернуть обновлённую."""
        pass

    @abstractmethod
    def remove_task(self, task_id: str) -> None:
        """Удалить задачу по ID, включая связанные сессии."""
        pass

    @abstractmethod
    def list_sessions(self) -> List[Dict[str, Any]]:
        """Получить список сессий, отсортированный по end_time по убыванию."""
        pass

    @abstractmethod
    def record_session(self, task: Optional[Dict[str, Any]], duration_seconds: int, finished: bool) -> None:
        """Записать новую сессию."""
        pass

    @abstractmethod
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Получить значение настройки по ключу с fallback."""
        pass

    @abstractmethod
    def set_setting(self, key: str, value: Any) -> None:
        """Установить значение настройки по ключу."""
        pass

    @abstractmethod
    def save_all(self) -> None:
        """Зафиксировать все изменения."""
        pass

    @abstractmethod
    def close(self) -> None:
        """Закрыть соединение с БД."""
        pass

from .bd import SQLiteDataStore  # Конкретная реализация
from .notifications import notify
from .timerservice import TimerService