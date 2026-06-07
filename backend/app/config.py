"""Application configuration loaded from environment variables.

Values can be supplied via a local ``.env`` file (see ``.env.example``) or real
environment variables. Environment variables take precedence and names are
case-insensitive (e.g. ``API_KEY`` maps to ``api_key``).
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Shared secret expected in the ``x-api-key`` header on every business endpoint.
    api_key: str = "dev-secret-key"

    # FMCSA QCMobile API web key. When empty (or mock_fmcsa is true) the backend
    # returns deterministic mock verification results so the demo never breaks.
    fmcsa_webkey: str = ""
    mock_fmcsa: bool = True

    # SQLite location. Defaults to a file in the working directory for local dev;
    # in the container this points at a mounted volume (e.g. /data/app.db).
    sqlite_path: str = "./app.db"

    # Comma-separated list of allowed CORS origins for the dashboard.
    cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:3000,http://127.0.0.1:3000"
    )

    # Negotiation policy.
    negotiation_max_markup: float = 0.08  # accept offers up to loadboard_rate * 1.08
    negotiation_max_rounds: int = 3

    # How many recent calls the dashboard returns.
    recent_calls_limit: int = 25

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
