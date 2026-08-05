from pathlib import Path

import dash_antd_components as dac
from docs.examples.other.affix import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_affix_page_tracks_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "affix-basic",
        "affix-change",
        "affix-container",
        "affix-dynamic-offset",
    ]

    markdown = (ROOT / "docs/other/affix.md").read_text(encoding="utf-8")
    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.affix.block-1 -->" in markdown
    assert "<!-- i18n:document.affix.block-2 -->" in markdown
    assert "<!-- api:Affix -->" in markdown


def test_affix_examples_cover_offsets_target_and_state():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    basic_layout = by_id["affix-basic"].layout()
    container_layout = by_id["affix-container"].layout()
    container_affix = container_layout.children[0].children[0]

    assert isinstance(basic_layout.children[0], dac.Affix)
    assert basic_layout.children[0].offsetTop == 20
    assert basic_layout.children[2].offsetBottom == 20
    assert isinstance(container_affix, dac.Affix)
    assert container_affix.target == "#affix-scroll-container"


def test_affix_callbacks_distinguish_state_and_offset():
    by_id = {demo.id: demo for demo in DEMOS}
    change = by_id["affix-change"]
    dynamic = by_id["affix-dynamic-offset"]

    assert 'Input("affix-change", "affixed")' in change.python_callback
    assert 'Input("affix-change", "n_changes")' in change.python_callback
    assert 'Output("affix-offset", "offsetTop")' in dynamic.python_callback
    assert 'Input("affix-offset", "affixed")' in dynamic.python_callback
    assert change.source == "dash"
    assert dynamic.source == "dash"


def test_affix_function_sources_are_complete_and_focused():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_affix_segmented_controls_keep_intrinsic_width():
    for demo in DEMOS:
        layout = demo.layout()
        for component in [layout, *layout._traverse()]:
            is_segmented = isinstance(component, dac.Segmented)
            is_button_group = isinstance(component, dac.RadioGroup) and getattr(component, "optionType", None) == "button"
            if not (is_segmented or is_button_group):
                continue
            if is_segmented and getattr(component, "block", False):
                continue
            assert (getattr(component, "style", None) or {}).get("width") == "fit-content", demo.id


def test_affix_fragment_resolves_target_and_tracks_changes():
    fragment = (ROOT / "src/components/fragments/Affix.tsx").read_text(encoding="utf-8")
    core = (ROOT / "src/components/core/other/Affix.tsx").read_text(encoding="utf-8")

    assert "document.querySelector(target)" in fragment
    assert "n_changes: (n_changes || 0) + 1" in fragment
    assert "renderRefableChild(children)" in fragment
    assert 'webpackChunkName: "async-layout"' in core
    assert 'group="data-display"' in core
