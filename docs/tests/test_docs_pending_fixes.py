from functools import wraps

import pytest
from dash import Dash, html
from dash.exceptions import PreventUpdate
from src.callbacks.extensions.dnd_kit import register_callbacks
from src.layouts.extensions.highlight.layout import options
from src.layouts.extensions.pdf.api import PARAMETERS, component_api_markdown, parameter_table
from src.metadata import component_api_metadata
from src.utils.catalog import CATEGORY_ICONS


def test_ecosystem_icon_represents_connected_packages():
    assert CATEGORY_ICONS["ecosystem"] == "deployment-unit-outlined"


def test_highlight_theme_demo_includes_every_public_theme():
    selector = options().children[0]
    actual = {option["value"] for option in selector.options}
    metadata = next(item for item in component_api_metadata().values() if item["displayName"] == "Highlight")
    theme = metadata["props"]["theme"]
    assert actual == {item["value"].strip("'\"") for item in theme["type"]["value"]}
    assert len(actual) == 23


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_pdf_download_parameters_have_bilingual_api_rows(locale):
    table = parameter_table(locale, ["downloadLabel", "showDownload"], PARAMETERS, "PDF")
    assert "| `downloadLabel` |" in table
    assert "| `showDownload` |" in table
    assert "Download PDF" in table
    assert ("Download link label" if locale == "en-us" else "下载链接文字") in table


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_pdf_api_supports_legacy_output_parameters(monkeypatch, locale):
    import dash_pdf_components as dpc
    from src.layouts.extensions.pdf import api

    original_init = dpc.PDF.__init__

    @wraps(original_init)
    def pdf_with_legacy_outputs(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        for name in ("mode", "n_clicks", "showDownload", "downloadLabel"):
            if name not in self._prop_names:
                self._prop_names.append(name)

    monkeypatch.setattr(api.dpc.PDF, "__init__", pdf_with_legacy_outputs)
    markdown = component_api_markdown(locale, "PDF")
    assert "| `mode` |" in markdown
    assert "viewer" in markdown and "download" in markdown and "blob" in markdown
    assert ("Generated output mode" if locale == "en-us" else "生成结果输出模式") in markdown
    assert "| `n_clicks` |" in markdown
    assert ("download link clicks" if locale == "en-us" else "下载链接被点击的次数") in markdown
    assert "| `showDownload` |" in markdown
    assert "| `downloadLabel` |" in markdown


def test_installed_pdf_properties_have_complete_descriptions():
    import dash_pdf_components as dpc

    assert set(dpc.PDF()._prop_names) <= PARAMETERS.keys()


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
    assert target.children == drag_label
    assert target.data["label"] == drag_label
    source, target = callback(
        {"type": "dragEnd", "canceled": False, "target": {"id": "basic-source"}},
        preferences,
    )
    assert source.children == drag_label
    assert target == drop_label
    with pytest.raises(PreventUpdate):
        callback({"type": "dragEnd", "canceled": True}, preferences)
