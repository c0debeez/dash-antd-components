"""Configuration for the documentation ASGI application."""

from pathlib import Path
from typing import Any, Literal, Mapping

from dotenv import load_dotenv
from pydantic import AliasChoices, Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

SOURCE_ROOT = Path(__file__).resolve().parent
DOCS_ROOT = SOURCE_ROOT.parent
RESOURCES_PATH = SOURCE_ROOT / "resources"
MARKDOWN_PATH = RESOURCES_PATH / "markdown"
LOCALE_PATH = RESOURCES_PATH / "locales"
FONT_SOURCE_PATH = RESOURCES_PATH / "fonts"
GENERATED_PATH = RESOURCES_PATH / "generated"
API_PATH = GENERATED_PATH / "api.json"
SEMANTIC_DOM_PATH = GENERATED_PATH / "semantic-dom.json"
ASSETS_PATH = SOURCE_ROOT / "assets"
CHART_EXAMPLES_PATH = RESOURCES_PATH / "chart" / "examples.json"
CHART_REFERENCES_PATH = RESOURCES_PATH / "chart" / "references.json"

load_dotenv(DOCS_ROOT / ".env.local")


class Settings(BaseSettings):
    """Validated runtime settings loaded from the environment."""

    model_config = SettingsConfigDict(
        env_file=DOCS_ROOT / ".env.local",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    testing: bool = False
    dev_tools: bool = Field(default=False, validation_alias=AliasChoices("dev_tools", "DOCS_DEV_TOOLS"))
    log_level: Literal["TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", validation_alias=AliasChoices("log_level", "DOCS_LOG_LEVEL")
    )
    log_dir: Path | None = Field(default=None, validation_alias=AliasChoices("log_dir", "DOCS_LOG_DIR"))
    log_rotation_mb: int = Field(default=100, ge=1, validation_alias=AliasChoices("log_rotation_mb", "DOCS_LOG_ROTATION_MB"))
    log_retention_days: int = Field(
        default=14, ge=1, validation_alias=AliasChoices("log_retention_days", "DOCS_LOG_RETENTION_DAYS")
    )
    access_log: bool = Field(default=True, validation_alias=AliasChoices("access_log", "DOCS_ACCESS_LOG"))
    access_log_slow_ms: int = Field(
        default=1000, ge=1, validation_alias=AliasChoices("access_log_slow_ms", "DOCS_ACCESS_LOG_SLOW_MS")
    )
    api_title: str = "OpenAPI Documentation"
    api_version: str = "v0.0.1"
    backend_api_url: HttpUrl | None = None
    backend_api_timeout: float = Field(default=120.0, gt=0)
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    openai_model: str | None = None
    chart_retrieval_top_k: int = Field(default=4, ge=0, le=10)
    redis_url: str | None = None
    socketio_room_ttl_seconds: int = Field(default=300, ge=1)


def load_settings(overrides: Mapping[str, Any] | None = None) -> Settings:
    """Create settings while accepting the former upper-case config keys."""
    values = {key.lower(): value for key, value in (overrides or {}).items()}
    return Settings(**values)


__all__ = [
    "API_PATH",
    "ASSETS_PATH",
    "DOCS_ROOT",
    "FONT_SOURCE_PATH",
    "CHART_EXAMPLES_PATH",
    "CHART_REFERENCES_PATH",
    "GENERATED_PATH",
    "LOCALE_PATH",
    "MARKDOWN_PATH",
    "RESOURCES_PATH",
    "SEMANTIC_DOM_PATH",
    "SOURCE_ROOT",
    "Settings",
    "load_settings",
]
