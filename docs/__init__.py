"""Documentation Flask application factory."""

from typing import Any, Mapping

from flask import Flask

from .config import Config


def create_app(config: Mapping[str, Any] | None = None) -> Flask:
    """Create and configure the documentation Flask application."""
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if config:
        app.config.from_mapping(config)

    from .api import register_api
    from .extensions import register_extensions

    register_extensions(app)
    register_api(app)
    return app


__all__ = ["create_app"]
