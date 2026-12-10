from typing import Annotated, Any

from pydantic import BeforeValidator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def split_comma(value: Any) -> Any:
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return value


CommaSeparated = Annotated[list[str], NoDecode, BeforeValidator(split_comma)]


class Settings(BaseSettings):
    strava_client_id: str
    strava_client_secret: str
    database_url: str
    # Direct (non-pooled) connection for migrations; falls back to database_url.
    database_url_unpooled: str | None = None
    redirect_uri: str = "http://localhost:8000/auth/strava/callback"
    cors_origins: CommaSeparated = ["http://localhost:5173"]
    sync_secret: str | None = None

    # env_ignore_empty: "SYNC_SECRET=" (as in .env.example) means unset, not "".
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_ignore_empty=True
    )


settings = Settings()
