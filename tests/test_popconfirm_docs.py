import re
from pathlib import Path

from docs.examples.feedback.popconfirm import DEMOS

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_REF_RE = re.compile(r'"function":\s*"([\w.]+)"')
FUNCTION_DEF_RE = re.compile(r"dacfuncs\.((?:\w+\.)+\w+)\s*=")


def test_popconfirm_function_sources_match_each_demo_exactly():
    for demo in DEMOS:
        references = set(FUNCTION_REF_RE.findall(demo.python_source))
        definitions = set(FUNCTION_DEF_RE.findall(demo.javascript_source))
        assert definitions == references, demo.id


def test_popconfirm_has_no_stretched_segmented_control():
    source = (ROOT / "docs" / "examples" / "feedback" / "popconfirm.py").read_text(encoding="utf-8")
    assert "dac.Segmented(" not in source


def test_popconfirm_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "feedback" / "popconfirm.md").read_text(encoding="utf-8")
    expected_ids = [
        "popconfirm-basic",
        "popconfirm-locale",
        "popconfirm-placement",
        "popconfirm-conditional",
        "popconfirm-custom-icon",
        "popconfirm-async",
        "popconfirm-trigger",
        "popconfirm-semantic-style",
        "popconfirm-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.popconfirm.block-1 -->" in markdown
    assert "<!-- i18n:document.popconfirm.block-2 -->" in markdown
    assert "<!-- api:Popconfirm -->" in markdown


def test_popconfirm_examples_cover_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    placement_source = by_id["popconfirm-placement"].python_source
    for placement in (
        "topLeft",
        "top",
        "topRight",
        "leftTop",
        "left",
        "leftBottom",
        "rightTop",
        "right",
        "rightBottom",
        "bottomLeft",
        "bottom",
        "bottomRight",
    ):
        assert f'"{placement}"' in placement_source
    assert 'arrow={"pointAtCenter": True}' in placement_source
    assert 'trigger=["click", "focus"]' in by_id["popconfirm-trigger"].python_source
    assert "QuestionCircleOutlined" in by_id["popconfirm-custom-icon"].python_source


def test_popconfirm_async_and_state_callbacks_are_explicit():
    by_id = {demo.id: demo for demo in DEMOS}
    async_callback = by_id["popconfirm-async"].python_callback
    state_callback = by_id["popconfirm-dash-state"].python_callback

    assert 'Input("popconfirm-async", "n_confirms")' in async_callback
    assert 'Output("popconfirm-async", "okButtonProps")' in async_callback
    assert "time.sleep(1)" in async_callback
    for prop in ("open", "n_confirms", "n_cancels", "n_popup_clicks"):
        assert f'Input("popconfirm-state", "{prop}")' in state_callback


def test_popconfirm_semantic_functions_and_fragment_state_are_supported():
    by_id = {demo.id: demo for demo in DEMOS}
    javascript = by_id["popconfirm-semantic-style"].javascript_source
    source = (ROOT / "src" / "components" / "fragments" / "Popconfirm.tsx").read_text(encoding="utf-8")

    assert "dacfuncs.popconfirm.semanticClassNames" in javascript
    assert "dacfuncs.popconfirm.semanticStyles" in javascript
    assert "retainOpenAfterConfirm" in source
    assert "suppressNextClose" in source
    assert "counters.current.confirms += 1" in source
    assert "renderRefableChild(children)" in source
