"""Фрейм истории сессий."""

from __future__ import annotations

import customtkinter as ctk

from backend import IDataStore

class HistoryFrame(ctk.CTkFrame):
    """Прокручиваемый фрейм для отображения истории сессий."""

    def __init__(self, parent, app, datastore: IDataStore):
        super().__init__(parent)
        self.app = app
        self.datastore = datastore

        header = ctk.CTkLabel(self, text="История сессий", font=ctk.CTkFont(size=18, weight="bold"))
        header.pack(anchor="nw", padx=12, pady=(12, 6))

        self.scroll = ctk.CTkScrollableFrame(self, width=600, height=400)
        self.scroll.pack(padx=12, pady=8, fill="both", expand=True)
        self.refresh()

    def refresh(self) -> None:
        """Обновить и отобразить сессии."""
        # Очистить виджеты
        for w in self.scroll.winfo_children():
            w.destroy()

        sessions = self.datastore.list_sessions()
        for s in sessions:
            title = s.get("task_title", "")
            start = s.get("start_time", "")
            end = s.get("end_time", "")
            dur = int(s.get("duration_seconds", 0))
            interrupted = s.get("interrupted", False)
            label_text = f"{title} — {dur // 60}m{dur % 60}s — {'прервано' if interrupted else 'завершено'}\n{start} → {end}"
            label = ctk.CTkLabel(self.scroll, text=label_text, anchor="w", justify="left")
            label.pack(anchor="w", padx=6, pady=6)