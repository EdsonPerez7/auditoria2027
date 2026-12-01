"""Configuracion centralizada desde variables de entorno (Zero Hardcoding Policy)."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # Aplicacion
    APP_NAME: str = Field(...)
    APP_ENV: str = Field(...)
    APP_VERSION: str = Field(...)
    API_V1_PREFIX: str = Field(...)
    BACKEND_HOST: str = Field(...)
    BACKEND_PORT: int = Field(...)
    CORS_ORIGINS: str = Field(...)
    SSOT_DIR: str = Field(...)

    # Seguridad / JWT
    JWT_SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: str = Field(...)
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(..., ge=5)
    DEFAULT_ADMIN_EMAIL: str = Field(...)
    DEFAULT_ADMIN_PASSWORD: str = Field(..., min_length=8)
    DEFAULT_ADMIN_FULL_NAME: str = Field(...)

    # Base de Datos
    DATABASE_URL: str = Field(...)

    # Wazuh
    WAZUH_API_URL: str = Field(...)
    WAZUH_API_USER: str = Field(...)
    WAZUH_API_PASSWORD: str = Field(...)
    WAZUH_INDEXER_URL: str = Field(...)
    WAZUH_INDEXER_USER: str = Field(...)
    WAZUH_INDEXER_PASSWORD: str = Field(...)
    WAZUH_VERIFY_SSL: bool = Field(default=False)
    WAZUH_SYNC_ALERT_LIMIT: int = Field(..., ge=1, le=500)
    WAZUH_MIN_ALERT_LEVEL: int = Field(..., ge=0, le=16)
    WAZUH_REQUEST_TIMEOUT_SECONDS: int = Field(..., ge=3, le=120)

    # Groq IA
    GROQ_API_KEY: str = Field(...)
    GROQ_API_BASE_URL: str = Field(...)
    GROQ_MODEL: str = Field(...)
    GROQ_TEMPERATURE: float = Field(..., ge=0.0, le=2.0)
    GROQ_MAX_TOKENS: int = Field(..., ge=128, le=8192)
    GROQ_TIMEOUT_SECONDS: int = Field(..., ge=5, le=120)

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def ssot_path(self) -> Path:
        return Path(self.SSOT_DIR)

    @property
    def sync_database_url(self) -> str:
        """URL sincrona derivada dinamicamente para Alembic."""
        return self.DATABASE_URL.replace("+asyncpg", "+psycopg2")

    @field_validator("WAZUH_API_URL", "WAZUH_INDEXER_URL", "GROQ_API_BASE_URL")
    @classmethod
    def strip_trailing_slash(cls, v: str) -> str:
        return v.rstrip("/")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

