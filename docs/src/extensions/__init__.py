"""ASGI integration registration for the documentation application."""

from fastapi import FastAPI

from .init_dash import init_dash
from .init_socketio import init_socketio


def register_extensions(app: FastAPI) -> None:
    """Bind protocol integrations to one FastAPI application."""
    init_socketio(app)
    init_dash(app)


__all__ = ["register_extensions"]
