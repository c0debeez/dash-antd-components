"""Publish checked-in documentation assets at their existing CDN URL paths."""

from __future__ import annotations

import shutil
from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parents[1]


def prepare_assets(root: Path = DOCS_ROOT) -> tuple[int, int]:
    source = root / "src/assets"
    target = root / "public/assets"
    if not source.is_dir():
        raise FileNotFoundError(f"Documentation assets not found: {source}")
    if target.is_symlink():
        raise ValueError(f"Generated asset directory must not be a symlink: {target}")
    shutil.copytree(source, target, dirs_exist_ok=True)
    files = [path for path in target.rglob("*") if path.is_file()]
    return len(files), sum(path.stat().st_size for path in files)


if __name__ == "__main__":
    count, size = prepare_assets()
    print(f"Prepared {count} CDN assets ({size:,} bytes) under public/assets.")
