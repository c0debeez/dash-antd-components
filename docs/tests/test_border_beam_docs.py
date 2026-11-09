from src.callbacks.other.border_beam import register_callbacks
from src.layouts.other.border_beam.layout import GRADIENT_PALETTES, dash_config, gradient
from src.utils.i18n import localize_component

import dash_antd_components as dac

from .component_helpers import component_props


def test_border_beam_gradient_demo_exposes_six_valid_palettes():
    options = component_props(gradient())["children"][0].options

    assert [option["value"] for option in options] == list(GRADIENT_PALETTES)
    assert all(stops[0]["percent"] == 0 and stops[-1]["percent"] == 100 for stops in GRADIENT_PALETTES.values())
    assert all(0 <= stop["percent"] <= 100 for stops in GRADIENT_PALETTES.values() for stop in stops)


def test_border_beam_palette_labels_follow_document_language():
    chinese = [option["label"] for option in component_props(gradient())["children"][0].options]
    english = [option["label"] for option in component_props(localize_component(gradient(), "en-us"))["children"][0].options]

    assert chinese == ["海洋", "日落", "极光", "森林", "余烬", "星云"]
    assert english == ["Ocean", "Sunset", "Aurora", "Forest", "Ember", "Nebula"]


def test_border_beam_api_matches_supported_antd_props():
    props = set(dac.BorderBeam()._prop_names)

    assert {"children", "color", "count", "duration", "lineWidth", "outset", "size", "prefixCls"} <= props
    assert {"autoFocus", "disabled", "rootClassName"}.isdisjoint(props)


def test_border_beam_dash_callback_output_is_always_mounted():
    layout = dash_config()

    assert component_props(layout)["children"][-1].id == "border-beam-state"
    assert component_props(layout)["children"][-1].language == "plain"


def test_border_beam_palette_callback_uses_default_for_unknown_selection():
    callbacks = []

    class App:
        def callback(self, *args, **kwargs):
            def collect(function):
                callbacks.append(function)
                return function

            return collect

    register_callbacks(App())
    select_palette = next(callback for callback in callbacks if callback.__name__ == "select_border_beam_palette")

    assert select_palette("forest") == GRADIENT_PALETTES["forest"]
    assert select_palette("unknown") == GRADIENT_PALETTES["ocean"]
