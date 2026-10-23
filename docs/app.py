"""ASGI and local development entry point for the documentation project."""

import os
from pathlib import Path

import uvicorn
from src.config import load_settings
from src.extensions.init_logging import configure_logging, finish_logging

from src import asgi_app, create_app

if __name__ not in {"__main__", "__mp_main__"}:
    fastapi_app = create_app()
    app = asgi_app(fastapi_app)


def main() -> None:
    """Run the documentation ASGI application from the docs directory."""
    # Uvicorn reload imports app:app in a child process; pass the local dev setting to it.
    os.environ["DOCS_DEV_TOOLS"] = "true"
    settings = load_settings()
    configure_logging(settings)
    docs_root = Path(__file__).resolve().parent
    project_root = docs_root.parent
    reload_excludes = [
        str(path)
        for path in (project_root / ".venv", docs_root / ".venv", project_root / "tests", docs_root / "tests")
        if path.is_dir()
    ]
    try:
        uvicorn.run(
            "app:app",
            host="127.0.0.1",
            port=8050,
            reload=True,
            reload_excludes=reload_excludes,
            log_config=None,
            access_log=False,
        )
    finally:
        finish_logging(settings)


if __name__ == "__main__":
    main()
