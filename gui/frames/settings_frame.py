"""Фрейм настроек приложения."""

from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from backend import IDataStore

class SettingsFrame(ctk.CTkFrame):
    """Фрейм для настроек: время фокуса, перерывы, уведомления."""

    def __init__(self, parent, app, datastore: IDataStore):
        super().__init__(parent)
        self.app = app
        self.datastore = datastore

        header = ctk.CTkLabel(self, text="Настройки", font=ctk.CTkFont(size=18, weight="bold"))
        header.pack(anchor="nw", padx=12, pady=(12, 6))

        frm = ctk.CTkFrame(self)
        frm.pack(padx=12, pady=8, anchor="nw")

        # Время фокуса
        ctk.CTkLabel(frm, text="Длительность сессии (мин)").grid(row=0, column=0, sticky="w", padx=6, pady=6)
        self.focus_entry = ctk.CTkEntry(frm)
        self.focus_entry.grid(row=0, column=1, padx=6, pady=6)
        self.focus_entry.insert(0, str(self.datastore.get_setting("focus_minutes", 25)))

        # Короткий перерыв
        ctk.CTkLabel(frm, text="Короткий перерыв (мин)").grid(row=1, column=0, sticky="w", padx=6, pady=6)
        self.short_entry = ctk.CTkEntry(frm)
        self.short_entry.grid(row=1, column=1, padx=6, pady=6)
        self.short_entry.insert(0, str(self.datastore.get_setting("short_break", 5)))

        # Длинный перерыв
        ctk.CTkLabel(frm, text="Длинный перерыв (мин)").grid(row=2, column=0, sticky="w", padx=6, pady=6)
        self.long_entry = ctk.CTkEntry(frm)
        self.long_entry.grid(row=2, column=1, padx=6, pady=6)
        self.long_entry.insert(0, str(self.datastore.get_setting("long_break", 15)))

        self.notify_switch = ctk.CTkSwitch(self, text="Уведомления (звуки/попапы)", command=self.on_toggle_notify)
        self.notify_switch.pack(padx=12, pady=12, anchor="nw")
        self.notify_switch.select() if self.datastore.get_setting("notify", True) else self.notify_switch.deselect()

        ctk.CTkButton(self, text="Сохранить", command=self.on_save).pack(padx=12, pady=6, anchor="nw")

    def on_toggle_notify(self) -> None:
        """Переключить настройку уведомлений."""
        self.datastore.set_setting("notify", self.notify_switch.get())

    def on_save(self) -> None:
        """Сохранить настройки с валидацией."""
        try:
            self.datastore.set_setting("focus_minutes", int(self.focus_entry.get()))
            self.datastore.set_setting("short_break", int(self.short_entry.get()))
            self.datastore.set_setting("long_break", int(self.long_entry.get()))
            messagebox.showinfo("Настройки", "Сохранено")
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте значения")