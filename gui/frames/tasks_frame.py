"""Фрейм управления задачами с разделением на активные и выполненные."""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from typing import Optional, Dict, Any, List

from backend import IDataStore
from ..assets_paths import ico_path

class TasksFrame(ctk.CTkFrame):
    """Фрейм для управления задачами: просмотр, создание, редактирование, удаление и переключение статуса."""

    def __init__(self, parent, app, datastore: IDataStore):
        super().__init__(parent)
        self.app = app
        self.datastore = datastore
        self.selected_task_id: Optional[str] = None
        self.current_task: Optional[Dict[str, Any]] = None

        self._setup_left_panel()
        self._setup_detail_panel()
        self.refresh()

    def _setup_left_panel(self) -> None:
        """Настроить левую панель со списками задач и кнопками."""
        left = ctk.CTkFrame(self, width=260)
        left.pack(side="left", fill="y", padx=(12, 6), pady=12)

        left_top = ctk.CTkFrame(left, fg_color="transparent")
        left_top.pack(side="top", fill="x")

        left_bottom = ctk.CTkFrame(left, fg_color="transparent")
        left_bottom.pack(side="bottom", fill="x")

        ctk.CTkLabel(left_top, text="Задачи",
                     anchor="s",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="s", padx=6, pady=(6, 12))

        # Список невыполненных задач
        active_label = ctk.CTkLabel(left_top, text="Не выполненные", font=ctk.CTkFont(size=14, weight="bold"))
        active_label.pack(anchor="w", padx=6, pady=(12, 4))

        self.active_listbox = tk.Listbox(left_top, width=35, height=12)
        self.active_listbox.pack(padx=10, pady=(0, 8), fill="x")
        self.active_listbox.bind("<<ListboxSelect>>", self.on_active_select)

        # Список выполненных задач
        completed_label = ctk.CTkLabel(left_top, text="Выполненные", font=ctk.CTkFont(size=14, weight="bold"))
        completed_label.pack(anchor="w", padx=6, pady=(0, 4))

        self.completed_listbox = tk.Listbox(left_top, width=35, height=12)
        self.completed_listbox.pack(padx=10, pady=(0, 8), fill="x")
        self.completed_listbox.bind("<<ListboxSelect>>", self.on_completed_select)

        # Кнопки действий
        ctk.CTkButton(left_bottom, text="Создать задачу", command=self.open_create_modal).pack(padx=6, pady=6)

        self.edit_btn = ctk.CTkButton(left_bottom, text="Редактировать", command=self.open_edit_modal, state="disabled")
        self.edit_btn.pack(side="left", padx=6, pady=6)

        self.complete_btn = ctk.CTkButton(left_bottom, text="Переключить статус", command=self.toggle_status, state="disabled")
        self.complete_btn.pack(side="left", padx=6, pady=6)

        self.delete_btn = ctk.CTkButton(left_bottom, text="Удалить задачу", command=self.delete_selected, state="disabled")
        self.delete_btn.pack(side="left", padx=6, pady=6)

        # Разделитель
        sep = ctk.CTkFrame(self, width=1, fg_color="#8a8a8a")
        sep.pack(side="left", fill="y", pady=12)

    def _setup_detail_panel(self) -> None:
        """Настроить правую панель с деталями задачи."""
        self.detail = ctk.CTkFrame(self)
        self.detail.pack(side="left", fill="both", expand=True, padx=12, pady=12)

        self.title_label = ctk.CTkLabel(self.detail, text="Выберите задачу",
                                        font=ctk.CTkFont(size=18, weight="bold"))
        self.title_label.pack(anchor="n", pady=(6, 4))

        self.desc_label = ctk.CTkLabel(self.detail, text="", wraplength=650, justify="left")
        self.desc_label.pack(anchor="n", pady=(0, 6))

        self.meta_label = ctk.CTkLabel(self.detail, text="")
        self.meta_label.pack(anchor="nw", pady=(0, 12))

        self.btn_frame = ctk.CTkFrame(self.detail)
        self.btn_frame.pack(anchor="s", side="bottom", pady=12, padx=12)
        self.start_btn = ctk.CTkButton(self.btn_frame, text="Запустить Pomodoro",
                                       command=self.launch_pomodoro_for_selected)
        self.start_btn.pack(side="bottom")

    def refresh(self) -> None:
        """Обновить списки задач без сброса выделения."""
        current_id = self.selected_task_id

        # Очистить списки
        self.active_listbox.delete(0, tk.END)
        self.completed_listbox.delete(0, tk.END)

        # Загрузить данные
        active_tasks: List[Dict[str, Any]] = self.datastore.list_tasks(completed=False)
        completed_tasks: List[Dict[str, Any]] = self.datastore.list_tasks(completed=True)

        # Заполнить списки
        self._fill_listbox(self.active_listbox, active_tasks, "● ")
        self._fill_listbox(self.completed_listbox, completed_tasks, "✓ ")

        # Восстановить деталь, если ID валидный
        if current_id:
            all_tasks: List[Dict[str, Any]] = self.datastore.list_tasks()
            task = next((t for t in all_tasks if t["id"] == current_id), None)
            if task:
                self.show_detail(task)
                self.complete_btn.configure(state="normal")
                self.delete_btn.configure(state="normal")
                self.edit_btn.configure(state="normal")
                self.start_btn.configure(state="normal")
            else:
                self.show_detail(None)
        else:
            self.show_detail(None)

    def _fill_listbox(self, listbox: tk.Listbox, tasks: List[Dict[str, Any]], prefix: str) -> None:
        """Заполнить Listbox задачами с префиксом."""
        for t in tasks:
            listbox.insert(tk.END, f"{prefix}{t.get('title', '<no title>')}")

    def on_active_select(self, evt) -> None:
        """Обработчик выбора в списке невыполненных задач."""
        sel = self.active_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        tasks = self.datastore.list_tasks(completed=False)
        if 0 <= idx < len(tasks):
            task = tasks[idx]
            self.selected_task_id = task["id"]
            self.current_task = task
            self.show_detail(task)

    def on_completed_select(self, evt) -> None:
        """Обработчик выбора в списке выполненных задач."""
        sel = self.completed_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        tasks = self.datastore.list_tasks(completed=True)
        if 0 <= idx < len(tasks):
            task = tasks[idx]
            self.selected_task_id = task["id"]
            self.current_task = task
            self.show_detail(task)

    def show_detail(self, task: Optional[Dict[str, Any]]) -> None:
        """Отобразить детали задачи."""
        if not task:
            self.selected_task_id = None
            self.current_task = None
            self.title_label.configure(text="Выберите задачу")
            self.desc_label.configure(text="")
            self.meta_label.configure(text="")
            self.start_btn.configure(state="disabled")
            self.complete_btn.configure(state="disabled")
            self.delete_btn.configure(state="disabled")
            self.edit_btn.configure(state="disabled")
            return

        self.selected_task_id = task["id"]
        self.current_task = task
        safe_title = task["title"].encode('utf-8').decode('utf-8')
        safe_desc = task.get("description", "").encode('utf-8').decode('utf-8')
        self.title_label.configure(text=safe_title)
        self.desc_label.configure(text=safe_desc)
        self.meta_label.configure(text=f'Примерное время выполнения: {task.get("est_minutes", 0)} мин')
        self.start_btn.configure(state="normal")
        self.complete_btn.configure(state="normal")
        self.delete_btn.configure(state="normal")
        self.edit_btn.configure(state="normal")

    def delete_selected(self) -> None:
        """Удалить выбранную задачу после подтверждения."""
        if not self.selected_task_id:
            return
        task_title = self.title_label.cget("text") or "задачу"
        if messagebox.askyesno("Удалить", f"Удалить '{task_title}'?"):
            self.datastore.remove_task(self.selected_task_id)
            self.refresh()
            self.show_detail(None)
            self.selected_task_id = None
            self.current_task = None

    def open_create_modal(self) -> None:
        """Открыть модальное окно создания новой задачи."""
        self._build_modal("Создать задачу", None, is_edit=False)

    def open_edit_modal(self) -> None:
        """Открыть модальное окно редактирования выбранной задачи."""
        if not self.selected_task_id or not self.current_task:
            return
        self._build_modal("Редактировать задачу", self.current_task, is_edit=True)

    def _build_modal(self, modal_title: str, task: Optional[Dict[str, Any]], is_edit: bool) -> None:
        """Построить общую модалку для создания/редактирования."""
        modal = ctk.CTkToplevel(self)
        modal.title(modal_title)
        modal.geometry("420x360")
        modal.resizable(False, False)
        modal.grab_set()

        ctk.CTkLabel(modal, text="Название").pack(anchor="w", padx=12, pady=(12, 0))
        title_entry = ctk.CTkEntry(modal)
        title_entry.pack(fill="x", padx=12, pady=(0, 8))
        if is_edit:
            title_entry.insert(0, task.get("title", ""))
            title_entry.focus_set()
        else:
            title_entry.focus_set()

        ctk.CTkLabel(modal, text="Описание").pack(anchor="w", padx=12, pady=(8, 0))
        desc_text = tk.Text(modal, height=8)
        desc_text.pack(fill="both", expand=False, padx=12, pady=(0, 8))
        if is_edit:
            desc_text.insert("1.0", task.get("description", ""))

        ctk.CTkLabel(modal, text="Оценочное время (мин)").pack(anchor="w", padx=12, pady=(8, 0))
        est_entry = ctk.CTkEntry(modal)
        est_entry.pack(fill="x", padx=12, pady=(0, 8))
        if is_edit:
            est_entry.insert(0, str(task.get("est_minutes", 0)))

        task_id_copy = self.selected_task_id if is_edit else None  # Захват ID

        def save_action():
            new_title = title_entry.get().strip()
            if not new_title:
                messagebox.showwarning("Внимание", "Название обязательно")
                return
            new_desc = desc_text.get("1.0", "end").strip()
            try:
                new_est = int(est_entry.get().strip()) if est_entry.get().strip() else 0
            except ValueError:
                new_est = task.get("est_minutes", 0) if is_edit else 0

            try:
                if is_edit and task_id_copy:
                    updated_task = self.datastore.update_task(
                        task_id_copy,
                        title=new_title.encode('utf-8').decode('utf-8'),
                        description=new_desc.encode('utf-8').decode('utf-8'),
                        est_minutes=new_est
                    )
                    if updated_task:
                        self.refresh()
                        self.show_detail(updated_task)
                        messagebox.showinfo("Редактирование", "Задача обновлена.")
                    else:
                        messagebox.showerror("Ошибка", "Не удалось обновить задачу.")
                else:
                    self.datastore.add_task(new_title, new_desc, new_est)
                    self.refresh()
                    messagebox.showinfo("Создание", "Задача создана.")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка сохранения: {str(e)}")
            finally:
                modal.destroy()

        btn_frame = ctk.CTkFrame(modal)
        btn_frame.pack(padx=12, pady=12)
        ctk.CTkButton(btn_frame, text="Отмена", command=modal.destroy).pack(side="right", padx=(12, 0))
        btn_text = "Сохранить" if is_edit else "Создать"
        ctk.CTkButton(btn_frame, text=btn_text, command=save_action).pack(side="left", padx=(0, 12))

    def launch_pomodoro_for_selected(self) -> None:
        """Запустить Pomodoro для выбранной задачи."""
        if not self.selected_task_id or not self.current_task:
            return
        self.app.start_pomodoro_for_task(task=self.current_task)

    def toggle_status(self) -> None:
        """Переключить статус выполнения задачи."""
        if not self.selected_task_id or not self.current_task:
            return

        new_status = not self.current_task.get("completed", False)
        updated_task = self.datastore.update_task(self.selected_task_id, completed=new_status)

        if updated_task:
            self.refresh()
            self.show_detail(updated_task)
            status_text = "выполненная" if new_status else "не выполненная"
            messagebox.showinfo("Статус", f"Задача отмечена как {status_text}.")
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить статус.")