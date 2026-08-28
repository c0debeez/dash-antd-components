"""Metadata supplied by the local or installed component distribution."""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Any, cast

import dash_antd_components as dac


def _json_resource(name: str) -> dict[str, Any]:
    resource = files(dac).joinpath(name)
    return cast(dict[str, Any], json.loads(resource.read_text(encoding="utf-8")))


def component_api_metadata() -> dict[str, Any]:
    """Return the generated Dash component metadata."""
    return _json_resource("metadata.json")


PACKAGE_METADATA = _json_resource("package-info.json")
LIBRARY_VERSION = dac.__version__
ANTD_VERSION = str(PACKAGE_METADATA["dependencies"]["antd"]).lstrip("^~")
