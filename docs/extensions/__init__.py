"""Flask extension registration for the documentation application."""

from flask import Flask

from .init_babel import babel, init_babel
from .init_dash import dash_app, init_dash


def register_extensions(app: Flask) -> None:
    """Bind all documentation extensions to an application instance."""
    init_babel(app)
    init_dash(app)


__all__ = ["babel", "dash_app", "register_extensions"]
