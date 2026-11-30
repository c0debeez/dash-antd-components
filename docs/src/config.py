"""Configuration for the documentation ASGI application."""

import os
from pathlib import Path
from typing import Any, Literal, Mapping

from dotenv import load_dotenv
from pydantic import Field, HttpUrl, field_validator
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
    dev_tools: bool = False
    site_url: HttpUrl = HttpUrl("https://www.dash-antd-components.com")
    site_indexable: bool = True
    google_site_verification: str | None = None
    log_level: Literal["TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_dir: Path | None = None
    log_split_files: bool = False
    log_rotation_mb: int = Field(default=100, ge=1)
    log_retention_days: int = Field(default=14, ge=1)
    access_log: bool = True
    access_log_slow_ms: int = Field(default=1000, ge=1)
    access_log_page_slow_ms: int = Field(default=2000, ge=1)
    access_log_callback_slow_ms: int = Field(default=500, ge=1)
    access_log_api_slow_ms: int = Field(default=10000, ge=1)
    access_log_metadata_summary_seconds: int = Field(default=60, ge=1)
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

    @field_validator("site_url")
    @classmethod
    def site_origin_only(cls, value: HttpUrl) -> HttpUrl:
        if value.path not in (None, "/") or value.query or value.fragment or value.username or value.password:
            raise ValueError("SITE_URL must be an HTTP(S) origin without credentials, path, query or fragment")
        return value


def load_settings(overrides: Mapping[str, Any] | None = None) -> Settings:
    """Create settings while accepting the former upper-case config keys."""
    values = {key.lower(): value for key, value in (overrides or {}).items()}
    settings = Settings(**values)
    if settings.redis_url is None and settings.dev_tools and not settings.testing and os.environ.get("VERCEL") != "1":
        settings.redis_url = "redis://127.0.0.1:6379/0"
    return settings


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
