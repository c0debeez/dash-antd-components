"""Exercise Image preview slots against Dash's development renderer."""

from dash import Dash, html

import dash_antd_components as dac

_IMAGE = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32'%3E%3C/svg%3E"


def test_image_preview_slots_accept_text_configuration_and_component_lists(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Image(src=_IMAGE, alt="text mask", preview={"mask": "Mask text"}),
            dac.Image(src=_IMAGE, alt="blur mask", preview={"mask": {"blur": True}}),
            dac.Image(src=_IMAGE, alt="no mask", preview={"mask": False}),
            dac.ImagePreviewGroup(
                [dac.Image(src=_IMAGE, alt="group thumbnail")],
                id="preview-group",
                preview={"closeIcon": [html.Span("Close", id="image-preview-close")]},
            ),
        ]
    )
    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    for alt in ("text mask", "blur mask", "no mask", "group thumbnail"):
        dash_duo.wait_for_element(f'img[alt="{alt}"]')

    dash_duo.find_element(".ant-image:has(img[alt='group thumbnail'])").click()
    dash_duo.wait_for_text_to_equal("#image-preview-close", "Close")
    assert dash_duo.get_logs() == []
