import time

from dash import Dash, Input, Output, html

import dash_antd_components as dac


def test_icon_and_iconfont_publish_click_props():
    components = (
        dac.Icon(icon="smile-outlined"),
        dac.Icon(html.Img(src="/assets/heart.svg")),
        dac.IconFont(scriptUrl="/assets/iconfont.js", type="icon-example"),
    )
    for component in components:
        assert "n_clicks" in component._prop_names
        assert "debounce" in component._prop_names


def test_asset_svg_icon_renders_and_publishes_clicks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Icon(
                id="custom-svg-icon",
                children=html.Img(src="/assets/heart.svg", alt=""),
                rotate=90,
                ariaLabel="custom circle",
                style={"color": "rgb(22, 119, 255)", "fontSize": 32},
            ),
            html.Div(id="custom-svg-clicks"),
        ]
    )

    @app.callback(Output("custom-svg-clicks", "children"), Input("custom-svg-icon", "n_clicks"))
    def show_clicks(n_clicks):
        return str(n_clicks or 0)

    dash_duo.start_server(app)
    icon = dash_duo.wait_for_element("#custom-svg-icon", timeout=30)
    dash_duo.wait_for_element("#custom-svg-icon img", timeout=30)
    assert icon.get_attribute("aria-label") == "custom circle"
    assert icon.value_of_css_property("font-size") == "32px"
    icon.click()
    dash_duo.wait_for_text_to_equal("#custom-svg-clicks", "1")
    assert dash_duo.get_logs() == []


def test_icon_and_iconfont_debounce_rapid_clicks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Icon(
                id="debounced-icon",
                icon="smile-outlined",
                debounce=150,
                style={"fontSize": 24},
            ),
            dac.IconFont(
                id="debounced-iconfont",
                scriptUrl="//at.alicdn.com/t/font_8d5l8fzk5b87iudi.js",
                type="icon-tuichu",
                debounce=True,
                style={"fontSize": 24},
            ),
            html.Div(id="icon-click-output"),
        ]
    )

    @app.callback(
        Output("icon-click-output", "children"),
        Input("debounced-icon", "n_clicks"),
        Input("debounced-iconfont", "n_clicks"),
    )
    def show_clicks(icon_clicks, iconfont_clicks):
        return f"Icon: {icon_clicks or 0}; IconFont: {iconfont_clicks or 0}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#icon-click-output", "Icon: 0; IconFont: 0", timeout=30)
    dash_duo.wait_for_element("#debounced-icon.anticon-smile", timeout=30)
    dash_duo.wait_for_element("#debounced-iconfont", timeout=30)

    dash_duo.driver.execute_script(
        """
        for (const id of ["debounced-icon", "debounced-iconfont"]) {
            const icon = document.getElementById(id);
            icon.click();
            icon.click();
            icon.click();
        }
        """
    )

    dash_duo.wait_for_text_to_equal("#icon-click-output", "Icon: 1; IconFont: 1", timeout=30)
    time.sleep(0.4)
    dash_duo.wait_for_text_to_equal("#icon-click-output", "Icon: 1; IconFont: 1")
