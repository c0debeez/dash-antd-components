"""Configuration for the documentation Flask application."""

from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parent


class Config:
    """Default documentation application configuration."""

    BABEL_DEFAULT_LOCALE = "zh_CN"
    BABEL_DEFAULT_TIMEZONE = "UTC"
    BABEL_DOMAIN = "docs"
    BABEL_TRANSLATION_DIRECTORIES = str(DOCS_ROOT / "locales")
