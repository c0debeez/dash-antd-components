"""Flask extension registration for the documentation application."""

from flask import Flask

from .init_api import api, init_api
from .init_babel import babel, init_babel
from .init_dash import dash_app, init_dash


def register_extensions(app: Flask) -> None:
    """Bind all documentation extensions to an application instance."""
    init_babel(app)
    init_api(app)
    init_dash(app)


__all__ = ["api", "babel", "dash_app", "register_extensions"]
