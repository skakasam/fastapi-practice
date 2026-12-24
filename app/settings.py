"""Application configuration and environment-supplied secrets."""

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = Path(__file__).resolve().parent / "configs"


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    app_title: str
    timezone: str
    database_echo: bool
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    maintenance_mode: bool
    min_name_length: int
    max_name_length: int
    min_price: int
    max_price: int


class AppSecrets(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file_encoding="utf-8", extra="ignore")

    database_url: SecretStr | None = None


class Settings(BaseModel):
    environment: Literal["local", "prod"]
    config: AppConfig
    secrets: AppSecrets


@lru_cache
def get_settings() -> Settings:
    environment = os.environ.get("APP_ENV", "local")
    if environment not in ("local", "prod"):
        raise ValueError(f"Invalid APP_ENV {environment!r}; expected 'local' or 'prod'")

    config_path = CONFIG_DIR / f"{environment}.yaml"
    with config_path.open(encoding="utf-8") as config_file:
        config = AppConfig.model_validate(yaml.safe_load(config_file))

    secrets = AppSecrets(
        _env_file=PROJECT_ROOT / ".env" if environment == "local" else None  # type: ignore
    )
    return Settings(environment=environment, config=config, secrets=secrets)
