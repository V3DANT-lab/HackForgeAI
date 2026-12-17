"""Settings management for HackForge AI.

Loads configuration from .env and the local SQLite settings table, and
persists user changes without ever logging or displaying the full API key.
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:  # pragma: no cover
    pass


class Settings:
    """Application settings backed by .env and SQLite."""

    DEFAULTS: Dict[str, str] = {
        "groq_api_key": "",
        "groq_model": "llama-3.1-8b-instant",
        "demo_mode": "0",
        "api_key_shown": "0",
        "theme": "dark",
        "window_width": "1150",
        "window_height": "750",
    }

    def __init__(self, db_get: callable, db_set: callable) -> None:
        self._get = db_get
        self._set = db_set
        self._load()

    def _load(self) -> None:
        for key, default in self.DEFAULTS.items():
            value = self._get(key, default)
            # .env takes precedence for the API key if not explicitly set in DB
            if key == "groq_api_key" and not value:
                env_value = os.getenv("GROQ_API_KEY", "")
                if env_value:
                    value = env_value
            setattr(self, key, value)

    @property
    def api_key_masked(self) -> str:
        """Return a safely masked version of the API key for display."""
        key = getattr(self, "groq_api_key", "") or ""
        if not key:
            return ""
        if len(key) <= 8:
            return "•" * len(key)
        return "•" * (len(key) - 4) + key[-4:]

    def get(self, key: str, default: str = "") -> str:
        return getattr(self, key, default)

    def set(self, key: str, value: str) -> None:
        setattr(self, key, value)
        try:
            self._set(key, value)
        except Exception:
            pass

    def as_dict(self) -> Dict[str, str]:
        return {key: getattr(self, key, default) for key, default in self.DEFAULTS.items()}

    def is_demo_mode(self) -> bool:
        return str(getattr(self, "demo_mode", "0")).lower() in ("1", "true", "yes")

    def has_api_key(self) -> bool:
        return bool(getattr(self, "groq_api_key", ""))
