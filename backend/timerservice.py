"""Сервис таймера для сессий Pomodoro."""

import time
from typing import Callable, Optional

class TimerService:
    """Универсальный сервис таймера для планирования тиков и пауз."""

    def __init__(self,
                 schedule_fn: Callable[[int, Callable], object],
                 cancel_fn: Callable[[object], None]):
        """
        Инициализация таймера
        :param schedule_fn: Callable объект, планирующий следующий тик и паузу
        :param cancel_fn: Callable объект, регулирующий поведение после отмены таймера
        """
        self.schedule_fn = schedule_fn
        self.cancel_fn = cancel_fn
        self._end_ts: Optional[float] = None # временная отметка когда таймер end
        self._remaining: int = 0 # Оставшееся время (в сек)
        self._running: bool = False
        self._after_id = None # хранение запланированного события
        self._task = None
        self.on_tick: Optional[Callable[[int], None]] = None #
        self.on_finish: Optional[Callable[[bool], None]] = None #

    def _now(self) -> float:
        """
        :return: настоящее время (ГГ-ММ-ДД:Час-Минута-Секунда.миллисек)
        """
        return time.monotonic()

    def start(self, duration_seconds: int, task=None) -> None:
        """
        Метод-запуск таймера
        :param duration_seconds: длительность таймера
        :param task: задача
        :return:
        """
        self._task = task
        self._end_ts = self._now() + duration_seconds
        self._remaining = duration_seconds
        self._running = True
        self._after_id = None
        self._schedule_tick(0) # планируем тик сразу же

    def _schedule_tick(self, delay_ms: int = 1000) -> None:
        """
        Планирование следующего тика для таймера
        :param delay_ms: кол-во миллисекунд, когда планировать следующий тик
        :return: None
        """

        # Планирование след. тика существует -> отменяем, ставим None
        if self._after_id is not None:
            try:
                self.cancel_fn(self._after_id)
            except Exception:
                pass
            self._after_id = None

        # Планирование следующего тика
        if self._running and self._end_ts is not None:
            self._after_id = self.schedule_fn(delay_ms, self._tick)

    def _tick(self) -> None:
        if not self._running or self._end_ts is None:
            return

        remaining = int(max(0, round(self._end_ts - self._now())))
        self._remaining = remaining

        if self.on_tick:
            try:
                self.on_tick(remaining)
            except Exception:
                pass

        if remaining <= 0:
            self._running = False
            self._after_id = None
            self._end_ts = None
            self._remaining = 0
            if self.on_finish:
                try:
                    self.on_finish(False)
                except Exception:
                    pass
            return

        self._schedule_tick(1000)

    def pause(self) -> None:
        if not self._running:
            return
        self._running = False
        if self._after_id is not None:
            try:
                self.cancel_fn(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self._end_ts:
            self._remaining = int(max(0, round(self._end_ts - self._now())))
        self._end_ts = None

    def resume(self) -> None:
        if self._running or self._remaining <= 0:
            return
        self._end_ts = self._now() + self._remaining
        self._running = True
        self._schedule_tick(0)

    def stop(self) -> int:
        if self._after_id is not None:
            try:
                self.cancel_fn(self._after_id)
            except Exception:
                pass
        self._after_id = None

        if self._running and self._end_ts:
            remaining = int(max(0, round(self._end_ts - self._now())))
        else:
            remaining = self._remaining

        self._running = False
        self._end_ts = None
        self._remaining = 0
        return remaining

    def is_running(self) -> bool:
        return self._running

    def remaining_seconds(self) -> int:
        if self._running and self._end_ts:
            return int(max(0, round(self._end_ts - self._now())))
        return self._remaining