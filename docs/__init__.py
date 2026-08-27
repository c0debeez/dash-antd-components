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

    from .clis import register_commands
    from .extensions import register_extensions
    from .routes import register_routes

    register_routes(app)
    register_extensions(app)
    register_commands(app)
    return app


__all__ = ["create_app"]
