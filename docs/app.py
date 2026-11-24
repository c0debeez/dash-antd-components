"""ASGI and local development entry point for the documentation project."""

import uvicorn
from src import asgi_app, create_app
from src.config import DOCS_ROOT, load_settings
from src.extensions.init_logging import configure_logging, finish_logging

if __name__ not in {"__main__", "__mp_main__"}:
    server = create_app()
    app = asgi_app(server)


def main() -> None:
    """Run the documentation ASGI application from the docs directory."""
    settings = load_settings()
    configure_logging(settings)
    try:
        uvicorn.run(
            "app:app",
            host="127.0.0.1",
            port=8050,
            reload=settings.dev_tools,
            log_config=None,
            access_log=False,
        )
    finally:
        finish_logging(settings)


if __name__ == "__main__":
    main()
