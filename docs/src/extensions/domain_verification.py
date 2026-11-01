"""Serve locally supplied root-level verification files before Dash's fallback."""

import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse

PUBLIC_DIR = Path(__file__).resolve().parents[2] / "public"
VERIFICATION_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.txt")


def _verification_endpoint(path: Path):
    def verification_file() -> FileResponse:
        if path.is_symlink() or not path.is_file():
            raise HTTPException(status_code=404)
        return FileResponse(
            path,
            media_type="text/plain",
            headers={"Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff"},
        )

    return verification_file


def register_domain_verification(app: FastAPI) -> None:
    """Only explicit, non-symlink TXT files in public/ become root routes."""
    if not PUBLIC_DIR.is_dir() or PUBLIC_DIR.is_symlink():
        return
    registered = {getattr(route, "path", None) for route in app.routes}
    for path in sorted(PUBLIC_DIR.glob("*.txt")):
        if not VERIFICATION_FILENAME.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            continue
        route_path = f"/{path.name}"
        if route_path in registered:
            raise ValueError(f"Verification file conflicts with an existing route: {route_path}")
        app.add_api_route(
            route_path,
            _verification_endpoint(path),
            methods=["GET", "HEAD"],
            include_in_schema=False,
            name=f"domain-verification:{path.name}",
        )
