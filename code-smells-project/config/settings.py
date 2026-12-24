"""Environment-driven application settings."""

from __future__ import annotations

import os
import secrets


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in ("1", "true", "yes", "on")


def _parse_origins(raw_origins: str) -> list[str]:
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


class Settings:
    """Centralized configuration loaded from environment variables."""

    SECRET_KEY: str = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG: bool = _parse_bool(os.environ.get("FLASK_DEBUG", "false"))
    HOST: str = os.environ.get("HOST", "127.0.0.1")
    PORT: int = int(os.environ.get("PORT", "5000"))
    DATABASE_PATH: str = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS: list[str] = _parse_origins(
        os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5000")
    )
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO").upper()
