"""Фрейм таймера Pomodoro."""

from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox
from typing import Dict, Any, Optional

from backend import IDataStore

class PomodoroFrame(ctk.CTkFrame):
    """Фрейм для отображения и управления таймером Pomodoro."""

    def __init__(self, parent, app, datastore: IDataStore):
        super().__init__(parent)
        self.app = app
        self.datastore = datastore
        self.task: Optional[Dict[str, Any]] = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        header = ctk.CTkLabel(self, text="Pomodoro-таймер", font=ctk.CTkFont(size=28, weight="bold"))
        header.pack(anchor="n", padx=12, pady=12)

        self.task_label = ctk.CTkLabel(self, text="Нет задачи", font=ctk.CTkFont(size=20))
        self.task_label.pack(anchor="n", pady=12)

        self.timer_label = ctk.CTkLabel(self, text="00:00", font=ctk.CTkFont(size=52, weight="bold"))
        self.timer_label.pack(pady=12, expand=True)

        self.progress = ctk.CTkProgressBar(self, width=400)
        self.progress.set(0)
        self.progress.pack(pady=6)

        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=8)
        self.pause_btn = ctk.CTkButton(btn_frame, text="Пауза", command=self.on_pause)
        self.pause_btn.grid(row=0, column=0, padx=8)
        self.resume_btn = ctk.CTkButton(btn_frame, text="Возобновить", command=self.on_resume)
        self.resume_btn.grid(row=0, column=1, padx=8)
        self.stop_btn = ctk.CTkButton(btn_frame, text="Стоп", command=self.on_stop)
        self.stop_btn.grid(row=0, column=2, padx=8)

    def set_task(self, task: Optional[Dict[str, Any]]) -> None:
        """Установить текущую задачу и обновить отображение."""
        self.task = task
        if task:
            self.task_label.configure(text=task["title"])
        else:
            self.task_label.configure(text="Free session")
        self.update_timer(self.app.timer_seconds_left)
        if "перерыв" in self.task_label.cget("text").lower() or "break" in self.task_label.cget("text").lower():
            self.timer_label.configure(text="00:00")

    def update_timer(self, seconds_left: int) -> None:
        """Обновить отображение таймера и прогресс."""
        mm = seconds_left // 60
        ss = seconds_left % 60
        self.timer_label.configure(text=f"{mm:02d}:{ss:02d}")

        focus = int(self.datastore.get_setting("focus_minutes", 25)) * 60
        progress = 0
        if focus > 0:
            progress = (focus - seconds_left) / focus
            progress = max(0, min(1, progress))
        self.progress.set(progress)

    def on_pause(self) -> None:
        self.app.pause_timer()

    def on_resume(self) -> None:
        self.app.resume_timer()

    def on_stop(self) -> None:
        if messagebox.askyesno("Стоп", "Остановить сессию и сохранить?"):
            self.app.stop_timer()