from __future__ import annotations

import ast
import re
from pathlib import Path

from dash.development.base_component import Component

from docs.examples.data_display.tour import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-display" / "tour.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Tour.tsx"
EXAMPLE_PATH = ROOT / "docs" / "examples" / "data_display" / "tour.py"
FUNCTION_DEFINITION = re.compile(r"dacfuncs\.(?P<reference>\w+\.[\w.]+)\s*=")

OFFICIAL_DEMO_IDS = {
    "tour-basic",
    "tour-non-modal",
    "tour-placement",
    "tour-mask",
    "tour-indicators",
    "tour-actions",
    "tour-gap",
    "tour-style-class",
}


def _demo_ids() -> set[str]:
    tree = ast.parse(EXAMPLE_PATH.read_text(encoding="utf-8"))
    return {
        call.args[0].value
        for call in ast.walk(tree)
        if isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "DemoSpec"
        and call.args
        and isinstance(call.args[0], ast.Constant)
        and isinstance(call.args[0].value, str)
    }


def test_tour_examples_cover_official_sections_and_dash_state():
    demo_ids = _demo_ids()
    assert OFFICIAL_DEMO_IDS <= demo_ids
    assert "tour-dash-state" in demo_ids
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_tour_markdown_renders_every_demo_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    for demo_id in _demo_ids():
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.tour.block-1 -->" in markdown
    assert "<!-- i18n:document.tour.block-2 -->" in markdown
    assert "<!-- api:Tour -->" in markdown


def test_tour_runtime_normalizes_steps_targets_and_dash_events():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")
    for behavior in (
        "normalizeItemSlots(",
        "resolveAntdProps(",
        "resolveProp(steps",
        "document.querySelector(selector)",
        "n_changes:",
        "n_closes:",
        "n_finishes:",
    ):
        assert behavior in source


def test_tour_function_examples_only_show_referenced_javascript():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        assert definitions == references, demo.id
