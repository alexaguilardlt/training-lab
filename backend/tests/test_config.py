import pytest
from pydantic import ValidationError

from app.config import Settings


@pytest.fixture(autouse=True)
def clean_optional_env(monkeypatch):
    for var in ("CORS_ORIGINS", "REDIRECT_URI", "SYNC_SECRET", "DATABASE_URL_UNPOOLED"):
        monkeypatch.delenv(var, raising=False)


def make_settings() -> Settings:
    # Ignore any local .env so tests only see the environment set here.
    return Settings(_env_file=None)


def test_defaults():
    settings = make_settings()

    assert settings.cors_origins == ["http://localhost:5173"]
    assert settings.redirect_uri == "http://localhost:8000/auth/strava/callback"
    assert settings.sync_secret is None
    assert settings.database_url_unpooled is None


def test_cors_origins_from_comma_separated_env(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://a.vercel.app, https://b.vercel.app,")

    assert make_settings().cors_origins == [
        "https://a.vercel.app",
        "https://b.vercel.app",
    ]


def test_database_url_is_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL")

    with pytest.raises(ValidationError, match="database_url"):
        make_settings()


def test_empty_env_vars_are_treated_as_unset(monkeypatch):
    monkeypatch.setenv("SYNC_SECRET", "")
    monkeypatch.setenv("CORS_ORIGINS", "")

    settings = make_settings()

    assert settings.sync_secret is None
    assert settings.cors_origins == ["http://localhost:5173"]
