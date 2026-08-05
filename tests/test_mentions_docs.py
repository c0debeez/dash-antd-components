from __future__ import annotations

import ast
import re
from pathlib import Path

from dash.development.base_component import Component

from docs.examples.data_entry import mentions

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_PATH = ROOT / "docs" / "examples" / "data_entry" / "mentions.py"
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "mentions.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Mentions.tsx"

OFFICIAL_DEMO_IDS = {
    "mentions-basic",
    "mentions-size",
    "mentions-variant",
    "mentions-async",
    "mentions-form",
    "mentions-prefix",
    "mentions-readonly",
    "mentions-placement",
    "mentions-clear",
    "mentions-auto-size",
    "mentions-status",
    "mentions-style-class",
}
FUNCTION_REFERENCE = re.compile(r'"function": "([^"]+)"')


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


def test_mentions_examples_cover_current_official_sections_and_dash_state():
    demo_ids = _demo_ids()
    assert OFFICIAL_DEMO_IDS <= demo_ids
    assert "mentions-dash-state" in demo_ids


def test_mentions_examples_construct_with_current_generated_component_props():
    assert all(isinstance(demo.layout(), Component) for demo in mentions.DEMOS)


def test_mentions_markdown_renders_every_demo_and_api_component():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    for demo_id in _demo_ids():
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- api:Mentions -->" in markdown
    assert "<!-- empty-demo -->" not in markdown


def test_mentions_fragment_exposes_json_safe_dash_event_state():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")
    for event_handler in (
        "onSearch",
        "onSelect",
        "onClear",
        "onFocus",
        "onBlur",
        "onPopupScroll",
        "onResize",
    ):
        assert event_handler in source
    for state_prop in (
        "searchValue",
        "searchPrefix",
        "selectedOption",
        "selectedPrefix",
        "resizeInfo",
    ):
        assert state_prop in source
    assert "serializeMentionOption(selectedOption)" in source
    assert "React.isValidElement(source.label) ? source.value : source.label" in source
    assert "normalizeOptions(resolvedOptions)" in source
    assert "resolveProp(" in source


def test_mentions_function_references_are_defined_by_each_example():
    referenced = set()
    for demo in mentions.DEMOS:
        references = set(FUNCTION_REFERENCE.findall(demo.python_source))
        referenced.update(references)
        for reference in references:
            assert f"window.dashAntdFunctions.{reference} = function" in demo.javascript_source

    assert referenced == {
        "mentions.checkMentions",
        "mentions.semanticStyles",
    }
