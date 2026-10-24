"""ASGI and local development entry point for the documentation project."""

import os

import uvicorn
from src.config import load_settings
from src.extensions.init_logging import configure_logging, finish_logging

from src import asgi_app, create_app

if __name__ not in {"__main__", "__mp_main__"}:
    fastapi_app = create_app()
    app = asgi_app(fastapi_app)


def main() -> None:
    """Run the documentation ASGI application from the docs directory."""
    os.environ["DEV_TOOLS"] = "true"
    settings = load_settings()
    configure_logging(settings)
    try:
        uvicorn.run(
            "app:app",
            host="127.0.0.1",
            port=8050,
            reload=True,
            log_config=None,
            access_log=False,
        )
    finally:
        finish_logging(settings)


if __name__ == "__main__":
    main()
