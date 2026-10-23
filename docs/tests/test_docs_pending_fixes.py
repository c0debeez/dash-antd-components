import pytest
from dash import Dash, html
from dash.exceptions import PreventUpdate
from src.callbacks.extensions.dnd_kit import register_callbacks
from src.layouts.extensions.highlight.layout import options
from src.metadata import component_api_metadata
from src.utils.catalog import CATEGORY_ICONS

from .component_helpers import component_props


def test_ecosystem_icon_represents_connected_packages():
    assert CATEGORY_ICONS["ecosystem"] == "deployment-unit-outlined"


def test_highlight_theme_demo_includes_every_public_theme():
    selector = component_props(options())["children"][0]
    actual = {option["value"] for option in selector.options}
    metadata = next(item for item in component_api_metadata().values() if item["displayName"] == "Highlight")
    theme = metadata["props"]["theme"]
    assert actual == {item["value"].strip("'\"") for item in theme["type"]["value"]}
    assert len(actual) == 23


@pytest.mark.parametrize(
    ("locale", "drag_label", "drop_label"),
    [("en-us", "Drag me", "Drop here"), ("zh-cn", "拖动我", "放到这里")],
)
def test_drag_end_preserves_current_locale(locale, drag_label, drop_label):
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = html.Div()
    register_callbacks(app)
    entry = next(value for key, value in app.callback_map.items() if "dnd-basic-source" in key)
    assert {"id": "preferences", "property": "data"} in entry["state"]
    callback = entry["callback"].__wrapped__
    preferences = {"locale": locale}
    source, target = callback(
        {"type": "dragEnd", "canceled": False, "target": {"id": "basic-target"}},
        preferences,
    )
    assert source is None
    assert component_props(target)["children"] == drag_label
    assert target.data["label"] == drag_label
    source, target = callback(
        {"type": "dragEnd", "canceled": False, "target": {"id": "basic-source"}},
        preferences,
    )
    assert component_props(source)["children"] == drag_label
    assert target == drop_label
    with pytest.raises(PreventUpdate):
        callback({"type": "dragEnd", "canceled": True}, preferences)
