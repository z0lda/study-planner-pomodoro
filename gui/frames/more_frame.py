"""Фрейм 'Больше' с информацией о приложении и экспортом."""

from __future__ import annotations

import customtkinter as ctk
import csv
from tkinter import messagebox

from backend import IDataStore

class MoreFrame(ctk.CTkFrame):
    """Фрейм с дополнительной информацией о приложении и функцией экспорта."""

    def __init__(self, parent, app, datastore: IDataStore):
        super().__init__(parent)
        self.app = app
        self.datastore = datastore

        header = ctk.CTkLabel(self, text="Больше", font=ctk.CTkFont(size=18, weight="bold"))
        header.pack(anchor="nw", padx=12, pady=(12, 6))

        info = ctk.CTkLabel(self, text="Study Planner & Pomodoro — demo\nАвтор: Вахлюев Вадим\nВерсия: 0.1",
                            justify="left")
        info.pack(anchor="nw", padx=12, pady=(0, 12))

        export_btn = ctk.CTkButton(self, text="Экспорт истории в CSV", command=self.export_csv)
        export_btn.pack(padx=12, pady=6, anchor="nw")

    def export_csv(self) -> None:
        """Экспортировать сессии в CSV-файл."""
        sessions = self.datastore.list_sessions()
        if not sessions:
            messagebox.showinfo("Экспорт", "Нет сессий для экспорта")
            return
        path = "sessions_export.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "task_id", "task_title", "start_time", "end_time", "duration_seconds", "interrupted"])
            for s in sessions:
                writer.writerow([s.get(k, "") for k in ["id", "task_id", "task_title", "start_time", "end_time", "duration_seconds", "interrupted"]])
        messagebox.showinfo("Экспорт", f"Экспортировано в {path}")