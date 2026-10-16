"""ASGI and local development entry point for the documentation project."""

import os
from pathlib import Path

import uvicorn

from src import asgi_app, create_app

fastapi_app = create_app()
app = asgi_app(fastapi_app)


def main() -> None:
    """Run the documentation ASGI application from the project root."""
    # Uvicorn reload imports app:app in a child process; pass the local dev setting to it.
    os.environ["DOCS_DEV_TOOLS"] = "true"
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8050,
        reload=True,
        reload_excludes=[
            str(Path(__file__).resolve().parents[1] / ".venv"),
            str(Path(__file__).resolve().parent / ".venv"),
            str(Path(__file__).resolve().parents[1] / "tests"),
            str(Path(__file__).resolve().parent / "tests"),
        ],
    )


if __name__ == "__main__":
    main()
