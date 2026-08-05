from __future__ import annotations

import re
from pathlib import Path

from dash.development.base_component import Component

from docs.examples.feedback.spin import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "feedback" / "spin.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Spin.tsx"

EXPECTED_DEMO_IDS = [
    "spin-basic",
    "spin-nested",
    "spin-delay",
    "spin-progress",
    "spin-fullscreen",
    "spin-size",
    "spin-description",
    "spin-custom-indicator",
    "spin-style-class",
    "spin-dash-state",
]
FUNCTION_DEFINITION = re.compile(
    r"dacfuncs\.(?P<reference>[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)"
    r"\s*=\s*(?:async\s+)?function\b"
)


def test_spin_page_covers_official_examples_dash_state_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert [demo.id for demo in DEMOS] == EXPECTED_DEMO_IDS
    assert [f"<!-- demo:{demo_id} -->" for demo_id in EXPECTED_DEMO_IDS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.spin.block-1 -->" in markdown
    assert "<!-- i18n:document.spin.block-2 -->" in markdown
    assert "<!-- api:Spin -->" in markdown


def test_spin_examples_construct_and_use_auto_placement():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    assert all(not demo.wide for demo in DEMOS)


def test_spin_examples_cover_current_serializable_official_api():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "delay=500" in by_id["spin-delay"].python_source
    assert 'value = "auto" if auto else percent' in by_id["spin-progress"].python_callback
    assert "fullscreen=True" in by_id["spin-fullscreen"].python_source
    assert 'description="加载中"' in by_id["spin-description"].python_source
    assert 'icon="LoadingOutlined"' in by_id["spin-custom-indicator"].python_source
    assert 'styles={"function": "spin.semanticStyles"}' in by_id["spin-style-class"].python_source


def test_spin_dash_callbacks_are_exposed():
    by_id = {demo.id: demo for demo in DEMOS}
    state = by_id["spin-dash-state"]

    assert state.source == "dash"
    assert 'Output("spin-state", "spinning")' in state.python_callback
    assert 'Output("spin-state", "percent")' in state.python_callback
    assert 'Output("spin-state", "description")' in state.python_callback


def test_spin_function_sources_are_complete_and_focused():
    references_by_demo = {}
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        references_by_demo[demo.id] = references
        assert definitions == references

    assert references_by_demo["spin-style-class"] == {"spin.semanticStyles"}
    assert all(not references for demo_id, references in references_by_demo.items() if demo_id != "spin-style-class")


def test_spin_fragment_renders_dash_slots_and_resolves_semantic_functions():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")

    assert "resolveAntdProps(" in source
    assert "renderDashSlot(indicator)" in source
    assert "renderDashSlot(description)" in source
    assert "renderDashSlot(children)" in source
    assert "getLoadingState(" in source
