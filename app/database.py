"""SQLite database layer for HackForge AI.

Handles persistent storage of generated/saved problems, statistics and
application settings. Designed for low-resource devices: simple schema,
parameterised queries, no ORM overhead.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class Database:
    """Lightweight SQLite wrapper for HackForge AI data."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn: Optional[sqlite3.Connection] = None
        self.connect()
        self.initialise()

    def connect(self) -> None:
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")

    def initialise(self) -> None:
        """Create tables on first launch if they do not exist."""
        assert self.conn is not None
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                theme TEXT,
                content TEXT NOT NULL,
                scores TEXT,
                created_at TEXT NOT NULL,
                is_demo INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_problems_created_at
                ON problems(created_at);
            CREATE INDEX IF NOT EXISTS idx_problems_title
                ON problems(title);
            """
        )
        self.conn.commit()
        self._seed_default_settings()

    def _seed_default_settings(self) -> None:
        defaults = {
            "groq_api_key": "",
            "groq_model": "llama-3.1-8b-instant",
            "demo_mode": "0",
            "api_key_shown": "0",
            "theme": "dark",
        }
        for key, value in defaults.items():
            self.set_setting(key, value)

    # ------------------------------------------------------------------
    # Settings helpers
    # ------------------------------------------------------------------
    def get_setting(self, key: str, default: str = "") -> str:
        assert self.conn is not None
        cur = self.conn.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        row = cur.fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        assert self.conn is not None
        self.conn.execute(
            "INSERT INTO settings(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.conn.commit()

    # ------------------------------------------------------------------
    # Problems
    # ------------------------------------------------------------------
    def save_problem(
        self,
        title: str,
        category: str,
        difficulty: str,
        content: Dict[str, Any],
        scores: Dict[str, int],
        theme: Optional[str] = None,
        is_demo: bool = False,
    ) -> int:
        """Insert a problem and return its new row id."""
        assert self.conn is not None
        now = datetime.now(timezone.utc).isoformat()
        cur = self.conn.execute(
            """
            INSERT INTO problems
                (title, category, difficulty, theme, content, scores,
                 created_at, is_demo, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                category,
                difficulty,
                theme,
                json.dumps(content, ensure_ascii=False),
                json.dumps(scores, ensure_ascii=False),
                now,
                1 if is_demo else 0,
                now,
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def get_problem(self, problem_id: int) -> Optional[Dict[str, Any]]:
        assert self.conn is not None
        cur = self.conn.execute(
            "SELECT * FROM problems WHERE id = ?", (problem_id,)
        )
        row = cur.fetchone()
        return dict(row) if row else None

    def list_problems(
        self,
        search: Optional[str] = None,
        demo_only: Optional[bool] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        assert self.conn is not None
        query = "SELECT * FROM problems"
        params: List[Any] = []
        conditions: List[str] = []

        if search:
            conditions.append("(title LIKE ? OR category LIKE ?)")
            like = f"%{search}%"
            params.extend([like, like])
        if demo_only is not None:
            conditions.append("is_demo = ?")
            params.append(1 if demo_only else 0)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cur = self.conn.execute(query, params)
        return [dict(row) for row in cur.fetchall()]

    def delete_problem(self, problem_id: int) -> bool:
        assert self.conn is not None
        cur = self.conn.execute("DELETE FROM problems WHERE id = ?", (problem_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def count_problems(self, demo_only: Optional[bool] = None) -> int:
        assert self.conn is not None
        if demo_only is None:
            cur = self.conn.execute("SELECT COUNT(*) AS c FROM problems")
        else:
            cur = self.conn.execute(
                "SELECT COUNT(*) AS c FROM problems WHERE is_demo = ?",
                (1 if demo_only else 0,),
            )
        return int(cur.fetchone()["c"])

    def count_evaluations(self) -> int:
        """Placeholder for future idea-evaluation persistence."""
        assert self.conn is not None
        cur = self.conn.execute("SELECT COUNT(*) AS c FROM problems")
        return int(cur.fetchone()["c"])

    def recent_problems(self, limit: int = 10) -> List[Dict[str, Any]]:
        assert self.conn is not None
        cur = self.conn.execute(
            "SELECT id, title, category, difficulty, created_at, is_demo "
            "FROM problems ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in cur.fetchall()]

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None
