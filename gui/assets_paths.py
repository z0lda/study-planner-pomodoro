"""Пути к ресурсам UI."""

import os
import sys

if getattr(sys, 'frozen', False):
    base = sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(sys.executable)


base = os.path.dirname(os.path.dirname(__file__))
tasks_img_path = os.path.join(base, "assets", "tasks.png")
timer_img_path = os.path.join(base, "assets", "timer_pomodoro.png")
history_img_path = os.path.join(base, "assets", "history.png")
settings_img_path = os.path.join(base, "assets", "setting.png")
more_img_path = os.path.join(base, "assets", "more.png")
ico_path = os.path.join(base, "assets", "ico.ico")