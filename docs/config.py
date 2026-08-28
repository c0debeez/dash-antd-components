"""Configuration for the documentation Flask application."""

from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parent


class Config:
    """Default documentation application configuration."""

    BABEL_DEFAULT_LOCALE = "zh_CN"
    BABEL_DEFAULT_TIMEZONE = "UTC"
    BABEL_DOMAIN = "docs"
    BABEL_TRANSLATION_DIRECTORIES = str(DOCS_ROOT / "locales")

    API_TITLE = "OpenAPI Documentation"
    API_VERSION = "v0.0.1"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/api"
    OPENAPI_RAPIDOC_PATH = "/docs"
