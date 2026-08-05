import re
from pathlib import Path

from docs.examples.data_display.timeline import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_DEFINITION = re.compile(r"dacfuncs\.(?P<reference>\w+\.[\w.]+)\s*=")


def test_timeline_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs/data-display/timeline.md").read_text(encoding="utf-8")
    expected_ids = [
        "timeline-basic",
        "timeline-variant",
        "timeline-pending-reverse",
        "timeline-alternate",
        "timeline-horizontal",
        "timeline-custom-icon",
        "timeline-mode-end",
        "timeline-title",
        "timeline-title-span",
        "timeline-semantic-items",
        "timeline-style-class",
        "timeline-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.timeline.block-1 -->" in markdown
    assert "<!-- i18n:document.timeline.block-2 -->" in markdown
    assert "<!-- api:Timeline,TimelineItem -->" in markdown


def test_timeline_examples_cover_current_official_api():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert 'variant="outlined"' in by_id["timeline-variant"].python_source
    assert 'variant="filled"' in by_id["timeline-variant"].python_source
    assert '"loading": True' in by_id["timeline-pending-reverse"].python_source
    assert 'mode="alternate"' in by_id["timeline-alternate"].python_source
    assert 'orientation="horizontal"' in by_id["timeline-horizontal"].python_source
    assert 'mode="end"' in by_id["timeline-mode-end"].python_source
    assert "titleSpan=" in by_id["timeline-title-span"].python_source
    assert '"rail": {"borderStyle": "dashed"}' in by_id["timeline-semantic-items"].python_source


def test_timeline_callbacks_and_semantic_function_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'Output("timeline-reverse", "reverse")' in by_id["timeline-pending-reverse"].python_callback
    assert 'Output("timeline-title", "mode")' in by_id["timeline-title"].python_callback
    assert 'Output("timeline-state", "mode")' in by_id["timeline-dash-state"].python_callback
    assert 'Output("timeline-state", "reverse")' in by_id["timeline-dash-state"].python_callback
    assert "dacfuncs.timeline.semanticStyles" in by_id["timeline-style-class"].javascript_source


def test_timeline_function_examples_only_show_referenced_javascript():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_timeline_fragment_resolves_functions_and_dash_slots():
    source = (ROOT / "src/components/fragments/Timeline.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps" in source
    assert 'normalizeItemSlots(items, ["content", "icon", "title"]' in source
    assert "renderDashSlotAtPath" in source
    assert "normalizeTimelineChildren" in source
