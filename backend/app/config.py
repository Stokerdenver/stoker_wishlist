from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_path: Path = BASE_DIR / "data" / "wishlist.db"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    og_timeout_seconds: float = 5.0
    og_max_bytes: int = 512_000
    create_rate_limit: str = "20/minute"
    reserve_rate_limit: str = "30/minute"
    og_rate_limit: str = "40/minute"

    @field_validator("database_path", mode="before")
    @classmethod
    def _path(cls, value: object) -> Path:
        return Path(str(value))

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
