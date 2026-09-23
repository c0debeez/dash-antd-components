import ast
import sys
from pathlib import Path

from docs import create_app
from docs.src.callbacks.app.routing import resolve_route
from docs.src.utils.catalog import PAGES_BY_KEY
from docs.src.utils.frontmatter import document_sources
from docs.src.utils.renderer import clear_document_caches, render_document, render_document_json


def test_frontmatter_is_the_page_manifest():
    sources = document_sources()

    assert set(PAGES_BY_KEY) == set(sources)
    assert all(PAGES_BY_KEY[key] is source.page for key, source in sources.items())
    assert PAGES_BY_KEY["sheet"].subgroup == "antv"
    assert PAGES_BY_KEY["button"].icon == "control-outlined"


def test_component_layouts_do_not_own_callback_registration():
    root = Path(__file__).parents[1] / "docs" / "src" / "layouts"
    for path in root.glob("*/*/layout.py"):
        functions = {node.name for node in ast.parse(path.read_text()).body if isinstance(node, ast.FunctionDef)}
        assert "register_callbacks" not in functions, path


def test_docs_functions_use_public_names():
    docs_source = Path(__file__).parents[1] / "docs" / "src"

    for path in docs_source.rglob("*.py"):
        functions = (
            node
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        )
        assert all(not function.name.startswith("_") or function.name.startswith("__") for function in functions), path


def test_content_callback_only_depends_on_route_and_locale():
    dash_app = create_app({"TESTING": True}).state.dash
    callback = next(value for key, value in dash_app.callback_map.items() if "content.children" in key)

    assert callback["inputs"] == [
        {"id": "route", "property": "data"},
        {"id": "locale", "property": "data"},
    ]


def test_route_resolution_keeps_component_hashes_out_of_page_identity():
    assert resolve_route("/", None) == ({"kind": "overview", "key": None}, None)
    assert resolve_route("/components/button", "#api") == ({"kind": "component", "key": "button"}, None)
    assert resolve_route("/components", "#button") == (
        {"kind": "component", "key": "button"},
        "/components/button",
    )


def test_document_layout_cache_returns_independent_payloads():
    dash_app = create_app({"TESTING": True}).state.dash
    clear_document_caches()

    first = render_document("rate", dash_app.get_relative_path, "zh-cn")
    second = render_document("rate", dash_app.get_relative_path, "zh-cn")

    assert render_document_json.cache_info().hits == 1
    assert first == second
    assert first is not second


def test_create_app_does_not_import_component_layout_modules():
    before = {name for name in sys.modules if name.startswith("docs.src.layouts.") and name.endswith(".layout")}
    create_app({"TESTING": True})
    after = {name for name in sys.modules if name.startswith("docs.src.layouts.") and name.endswith(".layout")}

    assert after == before


def test_docs_backend_uses_fastapi_without_flask_extensions():
    docs_root = Path(__file__).parents[1] / "docs"
    forbidden_modules = {"flask", "flask_babel", "flask_smorest", "flask_socketio"}

    for path in (docs_root / "src").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                imported = {alias.name.split(".", 1)[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported = {node.module.split(".", 1)[0]}
            else:
                continue
            assert imported.isdisjoint(forbidden_modules), path

    requirements = (docs_root / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "fastapi" in requirements
    assert "python-socketio" in requirements
    assert all(module.replace("_", "-") not in requirements for module in forbidden_modules)
