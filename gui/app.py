"""Главное окно приложения и базовая логика."""

import customtkinter as ctk
from typing import Dict, Any, Optional
from PIL import Image

from backend import IDataStore, notify
from backend.timerservice import TimerService
from gui.frames import tasks_frame, pomodoro_frame, history_frame, settings_frame, more_frame
from gui import assets_paths

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class StudyPlannerApp(ctk.CTk):
    """Главное окно приложения с навигацией по сайдбару и логикой Pomodoro."""

    def __init__(self, datastore: IDataStore):
        super().__init__()
        self.datastore = datastore
        self.title("Study Planner & Pomodoro")
        self.geometry("1000x560")
        self.minsize(700, 460)
        self.iconbitmap(assets_paths.ico_path) # Иконка программы

        # Настройка таймера
        self.timer = TimerService(
            schedule_fn=lambda ms, cb: self.after(ms, cb), # callback - .after
            cancel_fn=lambda aid: self.after_cancel(aid) # callback - .after_cancel
        )
        self.timer.on_tick = self._on_timer_tick
        self.timer.on_finish = self._on_timer_finish
        self.timer_seconds_left: int = 0

        self.pomodoro_cycles: int = 0
        self.current_mode: str = "focus"
        self.current_task: Optional[Dict[str, Any]] = None

        # Макет
        self._setup_layout()
        self._setup_sidebar()
        self._setup_frames()
        self.show_tasks()

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _setup_layout(self) -> None:
        self.sidebar = ctk.CTkFrame(self, width=42, corner_radius=5)
        self.sidebar.pack(side="left", fill="y")

        self.sidebar_top = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.sidebar_top.pack(side="top", fill="x")

        self.sidebar_bottom = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.sidebar_bottom.pack(side="bottom", fill="x")

        self.container = ctk.CTkFrame(self)
        self.container.pack(side="left", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def _setup_sidebar(self) -> None:
        # Кнопка задач
        tasks_img = Image.open(assets_paths.tasks_img_path)
        tasks_img_ctk = ctk.CTkImage(light_image=tasks_img, dark_image=tasks_img, size=(26, 26))
        self.btn_tasks = ctk.CTkButton(self.sidebar_top, image=tasks_img_ctk, text="", width=26, height=26,
                                       command=self.show_tasks)
        self.btn_tasks.pack(pady=(12, 6), padx=6)

        # Кнопка таймера
        timer_img = Image.open(assets_paths.timer_img_path)
        timer_img_ctk = ctk.CTkImage(light_image=timer_img, dark_image=timer_img, size=(26, 26))
        self.btn_timer = ctk.CTkButton(self.sidebar_top, image=timer_img_ctk, text="", width=26, height=26,
                                       command=self.show_pomodoro)
        self.btn_timer.pack(pady=(6, 6), padx=6)

        # Кнопка истории
        history_img = Image.open(assets_paths.history_img_path)
        history_img_ctk = ctk.CTkImage(light_image=history_img, dark_image=history_img, size=(26, 26))
        self.btn_history = ctk.CTkButton(self.sidebar_top, image=history_img_ctk, text="", width=26, height=26,
                                         command=self.show_history)
        self.btn_history.pack(pady=(6, 6), padx=6)

        # Кнопка настроек
        settings_img = Image.open(assets_paths.settings_img_path)
        settings_img_ctk = ctk.CTkImage(light_image=settings_img, dark_image=settings_img, size=(26, 26))
        self.btn_settings = ctk.CTkButton(self.sidebar_bottom, image=settings_img_ctk, text="", width=26, height=26,
                                          command=self.show_settings)
        self.btn_settings.pack(pady=(6, 6), padx=6)

        # Кнопка "Больше"
        more_img = Image.open(assets_paths.more_img_path)
        more_img_ctk = ctk.CTkImage(light_image=more_img, dark_image=more_img, size=(26, 26))
        self.btn_more = ctk.CTkButton(self.sidebar_bottom, image=more_img_ctk, text="", width=26, height=26,
                                      command=self.show_more)
        self.btn_more.pack(pady=(6, 12), padx=6)

    def _setup_frames(self) -> None:
        self.frames: Dict[str, ctk.CTkFrame] = {}
        self.frames["TasksFrame"] = tasks_frame.TasksFrame(self.container, self, self.datastore)
        self.frames["PomodoroFrame"] = pomodoro_frame.PomodoroFrame(self.container, self, self.datastore)
        self.frames["HistoryFrame"] = history_frame.HistoryFrame(self.container, self, self.datastore)
        self.frames["SettingsFrame"] = settings_frame.SettingsFrame(self.container, self, self.datastore)
        self.frames["MoreFrame"] = more_frame.MoreFrame(self.container, self, self.datastore)

        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

    def show_frame(self, name: str) -> None:
        """Поднять указанный фрейм наверх."""
        frame = self.frames.get(name)
        if frame:
            frame.tkraise()

    def show_tasks(self) -> None:
        """Показать фрейм задач и обновить."""
        self.frames["TasksFrame"].refresh()
        self.show_frame("TasksFrame")

    def show_pomodoro(self) -> None:
        self.show_frame("PomodoroFrame")

    def show_history(self) -> None:
        """Показать фрейм истории и обновить."""
        self.frames["HistoryFrame"].refresh()
        self.show_frame("HistoryFrame")

    def show_settings(self) -> None:
        self.show_frame("SettingsFrame")

    def show_more(self) -> None:
        self.show_frame("MoreFrame")

    # Управление таймером
    def start_pomodoro_for_task(self, task: Dict[str, Any]) -> None:
        """Запустить сессию Pomodoro для задачи."""
        self.current_task = task
        self.current_mode = "focus"
        self.pomodoro_cycles = 0
        focus_minutes = int(self.datastore.get_setting("focus_minutes", 25))
        total_seconds = focus_minutes * 60
        self.timer.start(total_seconds, task=task)
        self.timer_seconds_left = total_seconds
        self.frames["PomodoroFrame"].set_task(task)
        self.show_pomodoro()

    def pause_timer(self) -> None:
        """Поставить таймер на паузу."""
        self.timer.pause()
        self.timer_seconds_left = self.timer.remaining_seconds()

    def resume_timer(self) -> None:
        """Возобновить таймер."""
        self.timer.resume()

    def stop_timer(self) -> None:
        """Остановить таймер и записать сессию."""
        remaining = self.timer.stop()
        self.timer_seconds_left = 0
        focus = int(self.datastore.get_setting("focus_minutes", 25)) * 60
        duration = max(0, focus - remaining)
        if duration > 0:
            self.datastore.record_session(self.current_task, duration_seconds=duration, finished=False)
        self.frames["PomodoroFrame"].update_timer(0)
        self.current_task = None
        self.show_tasks()  # Вернуться к задачам после остановки

    # Колбэки таймера
    def _on_timer_tick(self, remaining_seconds: int) -> None:
        """Обновить отображение таймера на тике."""
        self.timer_seconds_left = remaining_seconds
        self.frames["PomodoroFrame"].update_timer(remaining_seconds)

    def _on_timer_finish(self, interrupted: bool) -> None:
        """Обработать завершение таймера."""
        if interrupted:
            return

        duration = int(self.datastore.get_setting("focus_minutes", 25)) * 60 if self.current_mode == "focus" else self.timer.remaining_seconds()
        self.datastore.record_session(self.current_task, duration_seconds=duration, finished=not interrupted)

        task_title = self.current_task.get("title", "Задача") if self.current_task else "Free session"

        if self.current_mode == "focus":
            self._handle_focus_end(task_title)
        elif self.current_mode == "short_break":
            self._handle_short_break_end(task_title)
        else:  # long_break
            self._handle_long_break_end(task_title)

    def _handle_focus_end(self, task_title: str) -> None:
        """Обработать конец фокус-сессии."""
        self._notify_and_switch_mode(task_title, "Фокус-сессия завершена! Время на перерыв.")
        self.pomodoro_cycles += 1
        short_break_min = self.datastore.get_setting("short_break", 5)
        self.timer.start(short_break_min * 60)
        self.current_mode = "short_break"
        self.frames["PomodoroFrame"].set_task({"title": "Короткий перерыв"})

    def _handle_short_break_end(self, task_title: str) -> None:
        """Обработать конец короткого перерыва."""
        if self.pomodoro_cycles % 4 == 0:
            self._notify_and_switch_mode(task_title, "4 цикла завершены! Длинный перерыв.")
            long_break_min = self.datastore.get_setting("long_break", 15)
            self.timer.start(long_break_min * 60)
            self.current_mode = "long_break"
            self.frames["PomodoroFrame"].set_task({"title": "Длинный перерыв"})
        else:
            self._notify_and_switch_mode(task_title, "Перерыв завершён! Новый фокус.")
            focus_min = self.datastore.get_setting("focus_minutes", 25)
            self.timer.start(focus_min * 60)
            self.current_mode = "focus"
            self.frames["PomodoroFrame"].set_task(self.current_task)

    def _handle_long_break_end(self, task_title: str) -> None:
        """Обработать конец длинного перерыва."""
        self._notify_and_switch_mode(task_title, "Длинный перерыв завершён! Вернитесь к задачам.")
        self.pomodoro_cycles = 0
        self.current_mode = "focus"
        self.show_tasks()

    def _notify_and_switch_mode(self, task_title: str, message: str) -> None:
        """Отправить уведомление и обновить режим."""
        notify(task_title, message)

    def on_close(self) -> None:
        """Обработать закрытие приложения."""
        self.datastore.save_all()
        self.datastore.close()
        self.destroy()