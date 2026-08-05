import re
from pathlib import Path

from docs.examples.feedback.progress import DEMOS

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_REF_RE = re.compile(r'"function":\s*"([\w.]+)"')
FUNCTION_DEF_RE = re.compile(r"dacfuncs\.((?:\w+\.)+\w+)\s*=")


def test_progress_function_sources_match_each_demo_exactly():
    for demo in DEMOS:
        references = set(FUNCTION_REF_RE.findall(demo.python_source))
        definitions = set(FUNCTION_DEF_RE.findall(demo.javascript_source))
        assert definitions == references, demo.id


def test_progress_has_no_stretched_segmented_control():
    source = (ROOT / "docs" / "examples" / "feedback" / "progress.py").read_text(encoding="utf-8")
    assert "dac.Segmented(" not in source


def test_progress_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs/feedback/progress.md").read_text(encoding="utf-8")
    expected_ids = [
        "progress-basic",
        "progress-circle",
        "progress-small-line",
        "progress-responsive-circle",
        "progress-small-circle",
        "progress-dynamic",
        "progress-format",
        "progress-dashboard",
        "progress-success",
        "progress-linecap",
        "progress-gradient",
        "progress-line-steps",
        "progress-circle-steps",
        "progress-size",
        "progress-percent-position",
        "progress-style-class",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.progress.block-1 -->" in markdown
    assert "<!-- i18n:document.progress.block-2 -->" in markdown
    assert "<!-- api:Progress -->" in markdown


def test_progress_examples_cover_current_official_api():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert 'gapPlacement="start"' in by_id["progress-dashboard"].python_source
    assert 'success={"percent": 30}' in by_id["progress-success"].python_source
    assert 'strokeLinecap="butt"' in by_id["progress-linecap"].python_source
    assert 'rounding={"function": "progress.floorRounding"}' in by_id["progress-line-steps"].python_source
    assert 'steps={"count": 8, "gap": 4}' in by_id["progress-circle-steps"].python_source
    assert 'percentPosition={"align": "center", "type": "inner"}' in by_id["progress-percent-position"].python_source
    assert 'styles={"function": "progress.semanticStyles"}' in by_id["progress-style-class"].python_source


def test_progress_dash_callback_synchronizes_progress_state():
    callback = {demo.id: demo for demo in DEMOS}["progress-dynamic"].python_callback

    assert 'Output("progress-dynamic-line", "percent")' in callback
    assert 'Output("progress-dynamic-circle", "percent")' in callback
    assert 'Output("progress-dynamic-state", "children")' in callback
    assert "ctx.triggered_id" in callback
    assert 'status = "success" if next_percent == 100 else "normal"' in callback


def test_progress_fragment_and_async_boundary_follow_existing_conventions():
    fragment = (ROOT / "src/components/fragments/Progress.tsx").read_text(encoding="utf-8")
    core = (ROOT / "src/components/core/feedback/Progress.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props" in fragment
    assert "const { format, percent, rounding, steps, ...progressProps } = resolved;" in fragment
    assert "Number(rounding(stepCount * (Number(percent) / 100)))" in fragment
    assert 'setAttribute("aria-valuenow", String(percent))' in fragment
    assert "{...progressProps}" in fragment
    assert "data-dash-is-loading" in fragment
    assert "{children}" not in fragment
    assert 'group="data-display"' in core
    assert 'webpackChunkName: "async-feedback"' in core
