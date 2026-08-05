from pathlib import Path

from docs.examples.feedback.message import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_message_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "feedback" / "message.md").read_text(encoding="utf-8")
    expected_ids = [
        "message-basic",
        "message-duration",
        "message-loading",
        "message-types",
        "message-stack",
        "message-update",
        "message-semantic-style",
        "message-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.message.block-1 -->" in markdown
    assert "<!-- i18n:document.message.block-2 -->" in markdown
    assert "<!-- api:Message -->" in markdown


def test_message_examples_cover_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "0 if persistent else 10" in by_id["message-duration"].python_source
    assert 'messageKey="message-loading"' in by_id["message-loading"].python_source
    assert 'stack={"threshold": 3}' in by_id["message-stack"].python_source
    assert "maxCount=5" in by_id["message-stack"].python_source
    assert 'messageKey="message-update-key"' in by_id["message-update"].python_source
    for message_type in ("success", "error", "warning", "info"):
        assert f'"{message_type}"' in by_id["message-types"].python_source


def test_message_callbacks_and_semantic_functions_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'set_props(\n        "message-loading"' in by_id["message-loading"].python_callback
    assert 'Input("message-state", "n_clicks")' in by_id["message-dash-state"].python_callback
    assert 'Input("message-state", "n_closes")' in by_id["message-dash-state"].python_callback
    javascript = by_id["message-semantic-style"].javascript_source
    assert "dacfuncs.message.semanticClassNames" in javascript
    assert "dacfuncs.message.semanticStyles" in javascript


def test_message_function_examples_only_show_referenced_javascript():
    references = set()
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        references.update(demo_references)
        assert shown == demo_references, demo.id

    assert references == {
        "message.semanticClassNames",
        "message.semanticStyles",
    }


def test_message_fragment_maps_open_update_and_events():
    source = (ROOT / "src" / "components" / "fragments" / "Message.tsx").read_text(encoding="utf-8")

    assert "api.open({" in source
    assert "key: messageKey" in source
    assert "api.destroy(messageKey)" in source
    assert "n_clicks: counters.current.clicks" in source
    assert "n_closes: counters.current.closes" in source
