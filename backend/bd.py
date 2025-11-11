"""Реализация хранилища данных на базе SQLite."""

import sqlite3
import json
import uuid
import sys
import os

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from . import IDataStore

DEFAULT_SETTINGS = {
    "focus_minutes": 25,
    "short_break": 5,
    "long_break": 15,
    "notify": True
}

class SQLiteDataStore(IDataStore):
    """Реализация IDataStore на SQLite."""

    def __init__(self, db_path: str = "study_planner.db"):
        if db_path is None:
            if getattr(sys, 'frozen', False):  # .exe
                db_path = os.path.join(sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(sys.executable),
                                       "study_planner.db")
            else:
                db_path = "study_planner.db"
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()
        self._init_default_settings()

    def _create_tables(self):
        """Создать таблицы БД, если их нет."""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    est_minutes INTEGER DEFAULT 0,
                    completed BOOLEAN DEFAULT FALSE
                )
            """)
            self.conn.commit()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    task_id TEXT,
                    task_title TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    duration_seconds INTEGER,
                    interrupted BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (task_id) REFERENCES tasks (id)
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_end_time ON sessions(end_time)")
            self.conn.commit()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Ошибка создания таблиц: {e}")
            self.conn.rollback()
            raise

    def _init_default_settings(self):
        """Инициализировать дефолтные настройки, если таблица пуста."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM settings")
        if cursor.fetchone()[0] == 0:
            for key, value in DEFAULT_SETTINGS.items():
                val_str = json.dumps(value) if not isinstance(value, str) else value
                cursor.execute("INSERT INTO settings (key, value) VALUES (?, ?)", (key, val_str))
            self.conn.commit()

    def list_tasks(self, completed: Optional[bool] = None) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        sql = "SELECT id, title, description, est_minutes, completed FROM tasks"
        params = []
        if completed is not None:
            sql += " WHERE completed = ?"
            params.append(completed)
        sql += " ORDER BY id"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [{"id": row[0], "title": row[1], "description": row[2] or "", "est_minutes": row[3], "completed": bool(row[4])} for row in rows]

    def add_task(self, title: str, description: str = "", est_minutes: int = 0) -> Dict[str, Any]:
        task_id = str(uuid.uuid4())
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (id, title, description, est_minutes, completed) VALUES (?, ?, ?, ?, ?)",
            (task_id, title, description, est_minutes, False)
        )
        self.conn.commit()
        return {"id": task_id, "title": title, "description": description, "est_minutes": est_minutes, "completed": False}

    def update_task(self, task_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        if not kwargs:
            return None
        cursor = self.conn.cursor()
        set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys()])
        cursor.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", list(kwargs.values()) + [task_id])
        if cursor.rowcount == 0:
            return None
        self.conn.commit()
        cursor.execute("SELECT id, title, description, est_minutes, completed FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            return {"id": row[0], "title": row[1], "description": row[2] or "", "est_minutes": row[3], "completed": bool(row[4])}
        return None

    def remove_task(self, task_id: str) -> None:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        cursor.execute("DELETE FROM sessions WHERE task_id = ?", (task_id,))
        self.conn.commit()

    def list_sessions(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, task_id, task_title, start_time, end_time, duration_seconds, interrupted
            FROM sessions ORDER BY end_time DESC
        """)
        rows = cursor.fetchall()
        return [
            {
                "id": row[0], "task_id": row[1], "task_title": row[2],
                "start_time": row[3], "end_time": row[4],
                "duration_seconds": row[5], "interrupted": bool(row[6])
            }
            for row in rows
        ]

    def record_session(self, task: Optional[Dict[str, Any]], duration_seconds: int, finished: bool) -> None:
        now = datetime.now()
        if duration_seconds is None:
            duration_seconds = int(self.get_setting("focus_minutes", 25)) * 60
        sess_id = str(uuid.uuid4())
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO sessions (id, task_id, task_title, start_time, end_time, duration_seconds, interrupted)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            sess_id,
            task.get("id") if task else None,
            task.get("title") if task else "Free session",
            (now - timedelta(seconds=duration_seconds)).isoformat(),
            now.isoformat(),
            duration_seconds,
            not finished
        ))
        self.conn.commit()

    def get_setting(self, key: str, default: Any = None) -> Any:
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row:
            try:
                return json.loads(row[0]) if row[0] else default
            except json.JSONDecodeError:
                return row[0]
        return default

    def set_setting(self, key: str, value: Any) -> None:
        val_str = json.dumps(value) if not isinstance(value, (str, int, bool)) else str(value)
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, val_str))
        self.conn.commit()

    def save_all(self) -> None:
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()