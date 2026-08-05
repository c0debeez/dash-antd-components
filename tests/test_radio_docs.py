from pathlib import Path

from dash.development.base_component import Component

from docs.examples.data_entry.radio import DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_radio_page_covers_the_official_demo_sections():
    markdown = (ROOT / "docs" / "data-entry" / "radio.md").read_text(encoding="utf-8")
    expected_ids = [
        "radio-basic",
        "radio-disabled",
        "radio-group",
        "radio-vertical",
        "radio-block",
        "radio-options",
        "radio-button",
        "radio-name",
        "radio-size",
        "radio-solid",
        "radio-style-class",
        "radio-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert all(f"<!-- demo:{demo_id} -->" in markdown for demo_id in expected_ids)
    assert "<!-- empty-demo -->" not in markdown


def test_radio_examples_are_executable_dash_layouts():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    titles_and_descriptions = " ".join(f"{demo.title} {demo.description}" for demo in DEMOS)
    assert "Radio.Group" not in titles_and_descriptions
    assert "RadioGroup" in titles_and_descriptions
    assert '"function": "radio.semanticClassNames"' in next(
        demo.python_source for demo in DEMOS if demo.id == "radio-style-class"
    )
    assert 'Input("radio-state", "value")' in next(demo.python_callback for demo in DEMOS if demo.id == "radio-dash-state")


def test_radio_group_runtime_normalizes_component_labels():
    source = (ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "RadioGroup.tsx").read_text(encoding="utf-8")
    radio_source = (ROOT / "src" / "components" / "fragments" / "Radio.tsx").read_text(encoding="utf-8")

    assert "normalizeOptions(options)" in source
    assert "renderDashSlot(children)" in source
    assert "resolveAntdProps" in source
    assert "resolveAntdProps" in radio_source
    assert "AntdRadio.Group" not in radio_source
