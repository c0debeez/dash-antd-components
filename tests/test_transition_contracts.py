import json
import subprocess
from pathlib import Path

import dash_antd_components as dac


def test_transition_has_a_json_safe_generated_interface():
    transition = dac.Transition(dac.Button("Toggle"), mode="view", effect="circular", duration=450)
    assert transition.to_plotly_json()["props"]["mode"] == "view"


def test_basic_form_controls_share_the_form_chunk():
    root = Path(__file__).resolve().parents[1]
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


def test_new_components_do_not_expand_config_provider_api():
    provider = dac.ConfigProvider()
    assert {"themeMode", "resolvedTheme"}.isdisjoint(provider._prop_names)
    metadata = json.loads((Path(dac.__file__).parent / "metadata.json").read_text())
    for name in ("Transition",):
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
