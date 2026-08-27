"""Vercel WSGI entry point for the standalone documentation project."""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

from flask import Flask

DOCS_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = DOCS_ROOT.parent
LOCAL_COMPONENT_PACKAGE = REPOSITORY_ROOT / "dash_antd_components"


def _prefer_local_component_package() -> None:
    """Prefer the repository checkout over an installed PyPI distribution."""
    if LOCAL_COMPONENT_PACKAGE.is_dir() and str(REPOSITORY_ROOT) not in sys.path:
        sys.path.insert(0, str(REPOSITORY_ROOT))


def _standalone_docs_package() -> ModuleType:
    """Load this directory as a package when Vercel uploads it as project root."""
    package_name = "_dash_antd_docs"
    existing = sys.modules.get(package_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(
        package_name,
        DOCS_ROOT / "__init__.py",
        submodule_search_locations=[str(DOCS_ROOT)],
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load the documentation application package")

    module = importlib.util.module_from_spec(spec)
    sys.modules[package_name] = module
    spec.loader.exec_module(module)
    return module


def _create_app() -> Flask:
    _prefer_local_component_package()
    if __package__:
        from . import create_app

        factory: Callable[[], Flask] = create_app
    else:
        factory = _standalone_docs_package().create_app
    return factory()


# Vercel requires the WSGI application to be exported as ``app``.
app = _create_app()


__all__ = ["app"]
