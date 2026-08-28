"""Filesystem paths shared by the documentation runtime and generators."""

from importlib.util import find_spec
from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = DOCS_ROOT.parent
MARKDOWN_PATH = DOCS_ROOT / "markdown"
API_PATH = DOCS_ROOT / "_generated" / "api.json"
ASSETS_PATH = DOCS_ROOT / "assets"
SEMANTIC_DOM_PATH = DOCS_ROOT / "_generated" / "semantic-dom.json"
LOCAL_COMPONENT_PACKAGE = REPOSITORY_ROOT / "dash_antd_components"


def is_local_component_import() -> bool:
    """Return whether Dash Ant Design is imported from this checkout."""
    spec = find_spec("dash_antd_components")
    if spec is None or spec.origin is None:
        return False
    return Path(spec.origin).resolve().is_relative_to(LOCAL_COMPONENT_PACKAGE.resolve())
