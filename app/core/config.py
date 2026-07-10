from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Amrutam Telemedicine API"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = Field(default="sqlite+aiosqlite:///./amrutam.db", alias="DATABASE_URL")
    jwt_secret: str = Field(default="change-me", alias="JWT_SECRET")
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    fernet_key: str = Field(
        default="Y2hhbmdlLW1lLWNoYW5nZS1tZS1jaGFuZ2UtbWUtY2hhbmdlLW1lLQ==",
        alias="FERNET_KEY",
    )
    auto_create_schema: bool = True
    cors_origins: list[str] = ["*"]
    otel_service_name: str = "amrutam-backend"
    otel_enabled: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
