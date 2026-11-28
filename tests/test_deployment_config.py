"""Pytest suite for deployment readiness: config secrets/env fallback and DB temp fallback."""

import sqlite3
import sys
from types import SimpleNamespace

from config import Settings, _get_secret_or_env
from database.db import DatabaseManager


def test_config_works_without_api_keys_or_secrets(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_MAPS_API_KEY", raising=False)

    s = Settings()
    assert s.GEMINI_API_KEY == ""
    assert s.has_gemini_key() is False
    assert s.has_openweather_key() is False
    assert s.has_google_maps_key() is False
    assert s.GEMINI_MODEL == "gemini-2.5-flash"


def test_config_reads_streamlit_secrets_safely(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    fake_st = SimpleNamespace(secrets={"GEMINI_API_KEY": "secret_cloud_val"})
    monkeypatch.setitem(sys.modules, "streamlit", fake_st)

    assert _get_secret_or_env("GEMINI_API_KEY") == "secret_cloud_val"


def test_database_falls_back_to_temp_on_unwritable_dir(monkeypatch, tmp_path):
    target_db = tmp_path / "readonly" / "test_fallback.db"
    orig_mkdir = type(target_db).mkdir

    def mock_mkdir(self, *args, **kwargs):
        if "readonly" in str(self):
            raise PermissionError("Simulated read-only mount")
        return orig_mkdir(self, *args, **kwargs)

    monkeypatch.setattr(type(target_db), "mkdir", mock_mkdir)
    db = DatabaseManager(db_path=target_db)
    assert db.using_temp_fallback is True
    assert db.db_path.exists()
    # Confirm CRUD still works on fallback path
    trip_id = db.create_trip(
        {
            "origin": "Lahore",
            "destination": "Gujranwala",
            "start_date": "2026-12-01",
            "end_date": "2026-12-02",
            "num_days": 2,
            "num_travelers": 2,
            "budget_pkr": 20000,
        }
    )
    assert db.get_trip(trip_id) is not None
    # Cleanup temp test DB
    try:
        db.db_path.unlink(missing_ok=True)
    except OSError:
        pass
