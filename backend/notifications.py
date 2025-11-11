"""Сервис уведомлений на базе Plyer."""

from plyer import notification
from gui.assets_paths import ico_path

def notify(title: str, message: str) -> None:
    """Отправить уведомление на рабочий стол."""
    notification.notify(
        title=title,
        message=message,
        app_icon=ico_path,
        timeout=5  # Секунды показа
    )