from pathlib import Path

from docs.examples.data_display.badge import DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_badge_markdown_tracks_all_official_examples():
    markdown = (ROOT / "docs/data-display/badge.md").read_text(encoding="utf-8")
    expected_ids = [
        "badge-basic",
        "badge-standalone",
        "badge-overflow",
        "badge-dot",
        "badge-dynamic",
        "badge-link",
        "badge-offset",
        "badge-size",
        "badge-status",
        "badge-colorful",
        "badge-ribbon",
        "badge-style-class",
        "badge-title",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.badge.block-1 -->" in markdown
    assert "<!-- i18n:document.badge.block-2 -->" in markdown
    assert "<!-- api:Badge,Ribbon -->" in markdown


def test_badge_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert "showZero=True" in by_id["badge-basic"].python_source
    assert "overflowCount=10" in by_id["badge-overflow"].python_source
    assert "dot=True" in by_id["badge-dot"].python_source
    assert "offset=[10, 10]" in by_id["badge-offset"].python_source
    assert 'size="medium"' in by_id["badge-size"].python_source
    assert 'status="processing"' not in by_id["badge-status"].python_source
    assert "PRESET_COLORS" in by_id["badge-colorful"].python_source
    assert "dac.Ribbon" in by_id["badge-ribbon"].python_source
    assert "classNames=" in by_id["badge-style-class"].python_source
    assert 'title="自定义悬停文字"' in by_id["badge-title"].python_source


def test_badge_dash_callbacks_control_standalone_and_dynamic_badges():
    by_id = {demo.id: demo for demo in DEMOS}
    standalone_callback = by_id["badge-standalone"].python_callback
    dynamic_callback = by_id["badge-dynamic"].python_callback

    assert 'Input("badge-standalone-switch", "checked")' in standalone_callback
    assert 'Output("badge-standalone-warning", "count")' in standalone_callback
    assert 'Output("badge-dynamic-count", "count")' in dynamic_callback
    assert 'Output("badge-dynamic-dot", "dot")' in dynamic_callback
    assert "ctx.triggered_id" in dynamic_callback


def test_badge_fragment_keeps_current_antd_defaults_and_refable_children():
    source = (ROOT / "src/components/fragments/Badge.tsx").read_text(encoding="utf-8")

    assert "dot: false" in source
    assert "overflowCount: 99" in source
    assert "showZero: false" in source
    assert "resolveAntdProps" in source
    assert "renderRefableChild(children)" in source
