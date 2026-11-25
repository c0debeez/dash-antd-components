"""Local launcher and Vercel ASGI entry point."""

import uvicorn
from src.config import SOURCE_ROOT, load_settings
from src.extensions.init_logging import configure_logging, finish_logging

from src import asgi_app, create_app

if __name__ not in {"__main__", "__mp_main__"}:
    server = create_app()
    app = asgi_app(server)


def main() -> None:
    settings = load_settings()
    # The reload supervisor only needs synchronous logging.
    configure_logging(settings, enqueue=False)
    try:
        uvicorn.run(
            "app:app",
            host="127.0.0.1",
            port=8050,
            reload=settings.dev_tools,
            reload_dirs=[str(SOURCE_ROOT)] if settings.dev_tools else None,
            log_config=None,
            access_log=False,
        )
    finally:
        finish_logging(settings)


if __name__ == "__main__":
    main()
