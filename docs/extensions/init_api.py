"""Flask-Smorest extension registration."""

from flask import Flask
from flask_smorest import Api

api = Api()


def init_api(app: Flask) -> None:
    """Bind the shared Flask-Smorest API to Flask."""
    api.init_app(app)
