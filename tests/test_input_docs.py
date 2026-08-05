import re
from pathlib import Path

from docs.examples.data_entry.input import DEMOS

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = ROOT / "docs" / "data-entry" / "input.md"
INPUT_FRAGMENT = ROOT / "src" / "components" / "fragments" / "Input.tsx"
PASSWORD_FRAGMENT = ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "PasswordInput.tsx"
TEXT_AREA_FRAGMENT = ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "TextAreaInput.tsx"
OTP_FRAGMENT = ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "OTPInput.tsx"
COMPOUND_PROPS = ROOT / "src" / "props" / "compound.ts"
FUNCTION_REFERENCE = re.compile(r'"function": "([^"]+)"')


def test_input_page_covers_official_non_debug_examples_and_dash_state():
    expected = {
        "input-basic",
        "input-size",
        "input-variant",
        "input-compact",
        "input-search",
        "input-search-loading",
        "input-textarea",
        "input-textarea-autosize",
        "input-otp",
        "input-tooltip",
        "input-prefix-suffix",
        "input-password",
        "input-clear",
        "input-count",
        "input-advanced-count",
        "input-status",
        "input-focus",
        "input-style-class",
        "input-dash-state",
    }
    assert {demo.id for demo in DEMOS} == expected

    markdown = MARKDOWN.read_text(encoding="utf-8")
    for demo_id in expected:
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- api:Input,PasswordInput,SearchInput,TextAreaInput,OTPInput -->" in markdown


def test_input_examples_use_semantic_dash_component_names_and_state_props():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "dac.CompactSpace" in by_id["input-compact"].python_source
    assert "dac.AddonSpace" in by_id["input-compact"].python_source
    assert "dac.SearchInput" in by_id["input-search"].python_source
    assert "dac.TextAreaInput" in by_id["input-textarea"].python_source
    assert "dac.PasswordInput" in by_id["input-password"].python_source
    assert "dac.OTPInput" in by_id["input-otp"].python_source

    search_callback = by_id["input-search"].python_callback
    assert '"searchValue"' in search_callback
    assert '"searchSource"' in search_callback
    assert '"n_searches"' in search_callback

    state_callback = by_id["input-dash-state"].python_callback
    assert 'Input("input-state-basic", "n_submit")' in state_callback
    assert 'Input("input-state-basic", "n_blur")' in state_callback
    assert 'Input("input-state-otp", "inputValues")' in state_callback


def test_function_reference_examples_show_only_their_required_browser_functions():
    by_id = {demo.id: demo for demo in DEMOS}

    otp_js = by_id["input-otp"].javascript_source
    assert "dacfuncs.input.otpUppercase" in otp_js
    assert "dacfuncs.input.otpSeparator" in otp_js
    assert "dacfuncs.input.countStrategy" not in otp_js

    count_js = by_id["input-advanced-count"].javascript_source
    assert "dacfuncs.input.countStrategy" in count_js
    assert "dacfuncs.input.countClip" in count_js
    assert "dacfuncs.input.otpUppercase" not in count_js

    style_js = by_id["input-style-class"].javascript_source
    for function_name in (
        "semanticStyles",
        "textAreaStyles",
        "passwordStyles",
        "otpStyles",
        "searchStyles",
    ):
        assert f"dacfuncs.input.{function_name}" in style_js
    assert "dacfuncs.input.otpUppercase" not in style_js


def test_input_function_references_are_defined_by_each_example():
    referenced = set()
    for demo in DEMOS:
        references = set(FUNCTION_REFERENCE.findall(demo.python_source))
        referenced.update(references)
        for reference in references:
            assert f"dacfuncs.{reference} = function" in demo.javascript_source

    assert referenced == {
        "input.countClip",
        "input.countStrategy",
        "input.otpSeparator",
        "input.otpStyles",
        "input.otpUppercase",
        "input.passwordStyles",
        "input.searchStyles",
        "input.semanticStyles",
        "input.textAreaStyles",
    }


def test_input_fragments_resolve_functions_and_control_password_visibility():
    input_source = INPUT_FRAGMENT.read_text(encoding="utf-8")
    assert "resolveAntdProps" in input_source
    assert "renderDashSlot(children)" in input_source
    assert "cleanAntdProps" not in input_source

    password_source = PASSWORD_FRAGMENT.read_text(encoding="utf-8")
    assert "props.visible === undefined" in password_source
    assert "{ visible: props.visible }" in password_source
    assert "n_visible_changes" in password_source

    text_area_source = TEXT_AREA_FRAGMENT.read_text(encoding="utf-8")
    assert "n_clears" in input_source
    assert "n_clears" in text_area_source
    assert "onClear" in input_source
    assert "onClear" in text_area_source


def test_input_compound_props_preserve_object_and_function_reference_unions():
    source = COMPOUND_PROPS.read_text(encoding="utf-8")

    assert "autoSize?: boolean | { minRows?: number; maxRows?: number };" in source
    assert "separator?: React.ReactNode | FunctionProps;" in source

    otp_source = OTP_FRAGMENT.read_text(encoding="utf-8")
    assert 'typeof resolvedProps.separator === "function"' in otp_source
    assert "renderDashSlotAtPath(resolvedProps.separator" in otp_source
