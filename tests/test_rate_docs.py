from pathlib import Path

from docs.examples.data_entry.rate import DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_rate_markdown_tracks_all_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "data-entry" / "rate.md").read_text(encoding="utf-8")
    expected_ids = [
        "rate-basic",
        "rate-size",
        "rate-half",
        "rate-copywriting",
        "rate-disabled",
        "rate-clear",
        "rate-character",
        "rate-character-function",
        "rate-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.rate.block-1 -->" in markdown
    assert "<!-- i18n:document.rate.block-2 -->" in markdown
    assert "<!-- api:Rate -->" in markdown


def test_rate_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'size="large"' in by_id["rate-size"].python_source
    assert 'size="small"' in by_id["rate-size"].python_source
    assert "allowHalf=True" in by_id["rate-half"].python_source
    assert "defaultValue=2.5" in by_id["rate-half"].python_source
    assert "tooltips=RATE_DESCRIPTIONS" in by_id["rate-copywriting"].python_source
    assert "allowClear=False" in by_id["rate-clear"].python_source
    assert 'icon="HeartOutlined"' in by_id["rate-character"].python_source
    assert 'characterRender={"function": "rate.numberCharacter"}' in by_id["rate-character-function"].python_source
    assert 'characterRender={"function": "rate.moodCharacter"}' in by_id["rate-character-function"].python_source


def test_rate_dash_state_and_function_references_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}
    state_callback = by_id["rate-dash-state"].python_callback
    javascript = by_id["rate-character-function"].javascript_source

    assert 'Input("rate-state", "value")' in state_callback
    assert 'Input("rate-state", "hoverValue")' in state_callback
    assert 'Input("rate-state", "n_focus")' in state_callback
    assert 'Input("rate-state", "n_blur")' in state_callback
    assert "dacfuncs.rate.numberCharacter" in javascript
    assert "dacfuncs.rate.moodCharacter" in javascript


def test_rate_fragment_maps_dash_events_and_resolves_character_functions():
    source = (ROOT / "src" / "components" / "fragments" / "Rate.tsx").read_text(encoding="utf-8")

    assert "resolveProp(antdProps, functionContext)" in source
    assert "onHoverChange={(hoverValue) => setProps?.({ hoverValue })}" in source
    assert "n_focus: (dashProps.n_focus || 0) + 1" in source
    assert "n_blur: (dashProps.n_blur || 0) + 1" in source
