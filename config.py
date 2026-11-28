"""
Centralized configuration module for PakTrip AI.
Supports both local environment variables (.env) and Streamlit Community Cloud Secrets
without crashing when st.secrets is unavailable (e.g., during pytest or CLI runs).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env if present
load_dotenv(BASE_DIR / ".env")


def _get_secret_or_env(key: str, default: str = "") -> str:
    """
    Resolve a configuration value from OS environment variables first,
    then safely check Streamlit Cloud `st.secrets` if available.
    """
    env_val = os.getenv(key)
    if env_val is not None and str(env_val).strip():
        return str(env_val).strip()

    try:
        import streamlit as st

        secrets = getattr(st, "secrets", None)
        if secrets is not None and key in secrets:
            val = secrets[key]
            if val is not None:
                return str(val).strip()
    except Exception:
        # Expected when running outside Streamlit or when no secrets.toml exists
        pass

    return default


class Settings:
    """Application settings resolved cleanly across local .env and Streamlit Cloud Secrets."""

    APP_NAME: str = "PakTrip AI"
    APP_TAGLINE: str = "Explore Pakistan, Plan Smarter."
    COUNTRY_SCOPE: str = "Pakistan"

    # Data & Assets Paths
    DATA_DIR: Path = BASE_DIR / "data"
    ASSETS_DIR: Path = BASE_DIR / "assets" / "images"
    DESTINATIONS_FILE: Path = DATA_DIR / "destinations.json"
    SAMPLE_GRAPH_FILE: Path = DATA_DIR / "sample_graph.json"
    SCHEMA_PATH: Path = BASE_DIR / "database" / "schema.sql"

    # Map Center & Bounds for Pakistan
    PAKISTAN_CENTER: tuple[float, float] = (30.3753, 69.3451)
    PAKISTAN_DEFAULT_ZOOM: int = 5
    PAKISTAN_LAT_BOUNDS: tuple[float, float] = (23.5, 37.5)
    PAKISTAN_LON_BOUNDS: tuple[float, float] = (60.8, 77.9)

    @property
    def GEMINI_API_KEY(self) -> str:
        return _get_secret_or_env("GEMINI_API_KEY", "")

    @property
    def GEMINI_MODEL(self) -> str:
        return _get_secret_or_env("GEMINI_MODEL", "gemini-2.5-flash") or "gemini-2.5-flash"

    @property
    def OPENWEATHER_API_KEY(self) -> str:
        return _get_secret_or_env("OPENWEATHER_API_KEY", "")

    @property
    def GOOGLE_MAPS_API_KEY(self) -> str:
        return _get_secret_or_env("GOOGLE_MAPS_API_KEY", "")

    @property
    def ROUTING_PROVIDER(self) -> str:
        return _get_secret_or_env("ROUTING_PROVIDER", "local_graph") or "local_graph"

    @property
    def PLACES_PROVIDER(self) -> str:
        return _get_secret_or_env("PLACES_PROVIDER", "local") or "local"

    @property
    def DATABASE_PATH(self) -> Path:
        db_rel = _get_secret_or_env("DATABASE_PATH", "database/paktrip.db") or "database/paktrip.db"
        return (BASE_DIR / db_rel) if not os.path.isabs(db_rel) else Path(db_rel)

    def has_gemini_key(self) -> bool:
        key = self.GEMINI_API_KEY
        return bool(key and key != "your_gemini_api_key_here")

    def has_openweather_key(self) -> bool:
        return bool(self.OPENWEATHER_API_KEY)

    def has_google_maps_key(self) -> bool:
        return bool(self.GOOGLE_MAPS_API_KEY)


settings = Settings()
