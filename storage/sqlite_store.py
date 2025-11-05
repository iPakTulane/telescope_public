from __future__ import annotations

import os
import sqlite3
import threading
from typing import Iterable, Optional, Set


class PreferenceStore:
    """SQLite-backed storage for user preferences and delivered law tracking."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or os.getenv("TELESCOPE_DB_PATH", "telescope.db")
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def _initialize(self) -> None:
        schema = """
        CREATE TABLE IF NOT EXISTS user_preferences (
            chat_id INTEGER PRIMARY KEY,
            language TEXT NOT NULL DEFAULT 'en',
            frequency TEXT NOT NULL DEFAULT 'off'
        );

        CREATE TABLE IF NOT EXISTS subscriptions (
            chat_id INTEGER NOT NULL,
            domain TEXT NOT NULL,
            PRIMARY KEY (chat_id, domain),
            FOREIGN KEY (chat_id) REFERENCES user_preferences(chat_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS delivered_laws (
            chat_id INTEGER NOT NULL,
            law_id TEXT NOT NULL,
            delivered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (chat_id, law_id),
            FOREIGN KEY (chat_id) REFERENCES user_preferences(chat_id) ON DELETE CASCADE
        );
        """
        with self._lock:
            self._conn.executescript(schema)
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            try:
                self._conn.commit()
            finally:
                self._conn.close()

    def reset(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                DELETE FROM delivered_laws;
                DELETE FROM subscriptions;
                DELETE FROM user_preferences;
                """
            )
            self._conn.commit()

    def _ensure_user(self, chat_id: int) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO user_preferences (chat_id) VALUES (?)",
                (chat_id,),
            )
            self._conn.commit()

    def get_domains(self, chat_id: int) -> Set[str]:
        self._ensure_user(chat_id)
        with self._lock:
            rows = self._conn.execute(
                "SELECT domain FROM subscriptions WHERE chat_id = ?",
                (chat_id,),
            ).fetchall()
        return {row["domain"] for row in rows}

    def add_subscription(self, chat_id: int, domain: str) -> None:
        normalized = domain.strip().lower()
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO subscriptions (chat_id, domain) VALUES (?, ?)",
                (chat_id, normalized),
            )
            self._conn.commit()

    def remove_subscription(self, chat_id: int, domain: str) -> None:
        normalized = domain.strip().lower()
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.execute(
                "DELETE FROM subscriptions WHERE chat_id = ? AND domain = ?",
                (chat_id, normalized),
            )
            self._conn.commit()

    def get_language(self, chat_id: int) -> str:
        self._ensure_user(chat_id)
        with self._lock:
            row = self._conn.execute(
                "SELECT language FROM user_preferences WHERE chat_id = ?",
                (chat_id,),
            ).fetchone()
        return row["language"] if row else "en"

    def set_language(self, chat_id: int, language: str) -> None:
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.execute(
                "UPDATE user_preferences SET language = ? WHERE chat_id = ?",
                (language, chat_id),
            )
            self._conn.commit()

    def get_frequency(self, chat_id: int) -> str:
        self._ensure_user(chat_id)
        with self._lock:
            row = self._conn.execute(
                "SELECT frequency FROM user_preferences WHERE chat_id = ?",
                (chat_id,),
            ).fetchone()
        return row["frequency"] if row else "off"

    def set_frequency(self, chat_id: int, frequency: str) -> None:
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.execute(
                "UPDATE user_preferences SET frequency = ? WHERE chat_id = ?",
                (frequency, chat_id),
            )
            self._conn.commit()

    def get_delivered_ids(self, chat_id: int) -> Set[str]:
        self._ensure_user(chat_id)
        with self._lock:
            rows = self._conn.execute(
                "SELECT law_id FROM delivered_laws WHERE chat_id = ?",
                (chat_id,),
            ).fetchall()
        return {row["law_id"] for row in rows}

    def add_delivered_ids(self, chat_id: int, law_ids: Iterable[str]) -> None:
        ids = {law_id for law_id in law_ids if law_id}
        if not ids:
            return
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.executemany(
                "INSERT OR IGNORE INTO delivered_laws (chat_id, law_id) VALUES (?, ?)",
                ((chat_id, law_id) for law_id in ids),
            )
            self._conn.commit()

    def clear_delivered_ids(self, chat_id: int) -> None:
        self._ensure_user(chat_id)
        with self._lock:
            self._conn.execute(
                "DELETE FROM delivered_laws WHERE chat_id = ?",
                (chat_id,),
            )
            self._conn.commit()
