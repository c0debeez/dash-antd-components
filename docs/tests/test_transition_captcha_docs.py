import ast

import pytest
from dash import Dash
from src.layouts.extensions.slider_captcha.layout import DEMOS as CAPTCHA_DEMOS
from src.layouts.extensions.transition.layout import DEMOS as TRANSITION_DEMOS
from src.utils.i18n import localize_component

import dash_antd_components as dac


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_new_demo_code_is_standalone_and_localized(locale):
    for demo in (*CAPTCHA_DEMOS, *TRANSITION_DEMOS):
        source = demo.python_source_for(locale)
        ast.parse(source)
        assert "from src." not in source
        if demo.id == "captcha-form":
            assert "import json" in source
            assert localize_component("请完成滑动验证", locale) in source
        if demo.id in ("transition-theme", "transition-content"):
            assert "window.dash_antd_components.runTransition" in source
            assert "dash_clientside.set_props" in source
    switch = next(demo for demo in TRANSITION_DEMOS if demo.id == "transition-theme")
    assert 'Input("transition-theme-state", "theme")' in switch.python_source_for(locale)
    assert 'Input("transition-theme-switch", "n_clicks")' in switch.python_source_for(locale)
    assert 'State("transition-theme-switch", "clickedChecked")' in switch.python_source_for(locale)
    assert 'Input("transition-theme-switch", "checked")' not in switch.python_source_for(locale)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_transition_examples_register_independently(locale):
    assert {demo.id for demo in TRANSITION_DEMOS} == {
        "transition-presence",
        "transition-collapse",
        "transition-retention",
        "transition-content",
        "transition-theme",
        "transition-configuration",
    }
    for demo in TRANSITION_DEMOS:
        app = Dash(__name__)
        namespace = {"dac": dac, "app": app}
        exec(compile(demo.python_source_for(locale), demo.id, "exec"), namespace)  # noqa: S102
        app.layout = namespace["layout"]
        assert app._callback_list
