import json
import subprocess
from pathlib import Path

import dash_antd_components as dac


def test_transition_and_captcha_have_json_safe_generated_interfaces():
    transition = dac.Transition(dac.Button("Toggle"), mode="view", effect="circular", duration=450)
    assert transition.to_plotly_json()["props"]["mode"] == "view"
    captcha = dac.SliderCaptcha(
        value=False, size="small", icon=dac.Icon(icon="right-outlined"), styles={"handle": {"color": "red"}}
    )
    assert captcha.to_plotly_json()["props"]["value"] is False
    assert captcha.to_plotly_json()["props"]["size"] == "small"
    assert {"icon", "successIcon"} <= set(captcha._children_props)
    assert "persistence" not in captcha._prop_names
    assert "onChange" not in captcha._prop_names


def test_slider_captcha_shares_the_form_chunk():
    root = Path(__file__).resolve().parents[1]
    wrapper = (root / "src/components/extensions/SliderCaptcha.tsx").read_text()
    assert 'webpackChunkName: "async-form-controls"' in wrapper
    assert "<AsyncBoundary" in wrapper
    for name in (
        "Input",
        "PasswordInput",
        "SearchInput",
        "TextAreaInput",
        "OTPInput",
        "Form",
        "FormItem",
        "FormList",
        "FormProvider",
        "FormErrorList",
        "Checkbox",
        "CheckboxGroup",
    ):
        source = (root / f"src/components/core/dataEntry/{name}.tsx").read_text()
        assert 'webpackChunkName: "async-form-controls"' in source, name
    main = (Path(dac.__file__).parent / "dash_antd_components.js").read_text()
    entry = (Path(dac.__file__).parent / "async-form-controls.js").read_text()
    assert "dac-captcha-shine" not in main
    assert "dac-captcha-shine" in entry


def test_new_components_do_not_expand_config_provider_api():
    provider = dac.ConfigProvider()
    assert {"themeMode", "resolvedTheme"}.isdisjoint(provider._prop_names)
    metadata = json.loads((Path(dac.__file__).parent / "metadata.json").read_text())
    for name in ("SliderCaptcha", "Transition"):
        props = next(item["props"] for item in metadata.values() if item["displayName"] == name)
        assert "setProps" in props
        assert all(prop.get("description") for prop in props.values())


def test_view_transition_queue_and_synchronous_update_contract():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(  # noqa: S603
        ["node", str(root / "tests/js/view-transition.cjs")],  # noqa: S607
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
