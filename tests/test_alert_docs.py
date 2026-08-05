from pathlib import Path

import dash_antd_components as dac
from docs.examples.feedback.alert import ALERT_JS, DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_alert_page_tracks_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "alert-basic",
        "alert-style",
        "alert-filled",
        "alert-closable",
        "alert-description",
        "alert-icon",
        "alert-banner",
        "alert-custom-icon",
        "alert-action",
        "alert-title-alignment",
        "alert-error-boundary",
        "alert-style-class",
        "alert-dash-state",
    ]


def test_alert_examples_use_supported_dash_props():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    basic = by_id["alert-basic"].layout()
    boundary = by_id["alert-error-boundary"].layout()
    closable = by_id["alert-closable"].layout().children[0]

    assert isinstance(basic, dac.Alert)
    assert basic.title == "成功提示文字"
    assert basic.type == "success"
    assert isinstance(boundary, dac.AlertErrorBoundary)
    assert isinstance(closable.closable["closeIcon"], dac.Icon)


def test_alert_close_events_and_semantic_styles_are_explicit():
    by_id = {demo.id: demo for demo in DEMOS}
    closable_callback = by_id["alert-closable"].python_callback
    state_callback = by_id["alert-dash-state"].python_callback

    assert 'Input("alert-closable", "n_closes")' in closable_callback
    assert 'Input("alert-closable", "n_after_closes")' in closable_callback
    assert 'Input("alert-state", "n_closes")' in state_callback
    assert by_id["alert-dash-state"].source == "dash"
    assert "dacfuncs.alert.semanticStyles" in ALERT_JS
    assert "var(--ant-color-success-bg)" in ALERT_JS


def test_alert_function_examples_only_show_referenced_javascript():
    references = set()
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        references.update(demo_references)
        assert shown == demo_references, demo.id

    assert references == {"alert.semanticStyles"}


def test_alert_markdown_and_fragments_are_aligned():
    markdown = (ROOT / "docs/feedback/alert.md").read_text(encoding="utf-8")
    alert_source = (ROOT / "src/components/fragments/Alert.tsx").read_text(encoding="utf-8")
    boundary_source = (ROOT / "src/components/fragments/AlertErrorBoundary.tsx").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.alert.block-1 -->" in markdown
    assert "<!-- i18n:document.alert.block-2 -->" in markdown
    assert "<!-- api:Alert,AlertErrorBoundary -->" in markdown
    assert "const resolvedClosable = resolved.closable" in alert_source
    assert "renderDashSlot(closeConfig.closeIcon" in alert_source
    assert "AntdAlert.ErrorBoundary" in boundary_source
