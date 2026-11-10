from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_inactive_examples_do_not_override_global_loading_bar(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.LoadingBar(id="global-progress", trickle=False, speed=30),
            html.Button("Mount examples", id="mount"),
            html.Button("Remove examples", id="remove"),
            html.Div(id="examples"),
        ],
        id="provider",
        theme={"token": {"colorPrimary": "#1677ff"}},
    )

    @app.callback(Output("examples", "children"), Input("mount", "n_clicks"), prevent_initial_call=True)
    def mount(_):
        return [
            dac.LoadingBar(id="basic-progress", color="#ff4d4f", height=3),
            dac.LoadingBar(
                id="custom-progress",
                color="#52c41a",
                height=4,
                showSpinner=True,
                trickle=False,
                speed=30,
                template='<div class="bar" role="bar" data-custom="true"><div class="peg"></div></div>'
                '<div class="spinner" role="spinner"><div class="spinner-icon"></div></div>',
            ),
        ]

    app.clientside_callback(
        "function(n) { return n ? [] : dash_clientside.no_update; }",
        Output("examples", "children", allow_duplicate=True),
        Input("remove", "n_clicks"),
        prevent_initial_call=True,
    )
    dash_duo.start_server(app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 15)

    def set_props(component_id, props):
        driver.execute_script("dash_clientside.set_props(arguments[0], arguments[1]);", component_id, props)

    def expect(color, height, spinner=False, custom=False):
        wait.until(
            lambda browser: browser.execute_script(
                """
            const bar = document.querySelector('#nprogress .bar');
            if (!bar) return false;
            const style = getComputedStyle(bar);
            return style.backgroundColor === arguments[0] && parseFloat(style.height) === arguments[1] &&
                !!document.querySelector('#nprogress .spinner') === arguments[2] &&
                bar.hasAttribute('data-custom') === arguments[3];
        """,
                color,
                height,
                spinner,
                custom,
            )
        )

    def stop(component_id):
        set_props(component_id, {"spinning": False})
        wait.until(lambda browser: not browser.find_elements(By.ID, "nprogress"))

    set_props("global-progress", {"spinning": True})
    expect("rgb(22, 119, 255)", 1)
    dash_duo.find_element("#mount").click()
    dash_duo.wait_for_element("#custom-progress")
    expect("rgb(22, 119, 255)", 1)
    set_props("custom-progress", {"color": "#faad14", "height": 8, "showSpinner": False})
    wait.until(lambda browser: "#faad14" in browser.find_element(By.ID, "custom-progress").get_attribute("textContent"))
    expect("rgb(22, 119, 255)", 1)
    stop("global-progress")

    set_props("custom-progress", {"spinning": True, "color": "#52c41a", "height": 4, "showSpinner": True})
    expect("rgb(82, 196, 26)", 4, spinner=True, custom=True)
    stop("custom-progress")
    set_props("global-progress", {"spinning": True})
    expect("rgb(22, 119, 255)", 1)
    dash_duo.find_element("#remove").click()
    wait.until(lambda browser: not browser.find_elements(By.ID, "custom-progress"))
    expect("rgb(22, 119, 255)", 1)
    set_props("provider", {"theme": {"token": {"colorPrimary": "#722ed1"}}})
    expect("rgb(114, 46, 209)", 1)
    stop("global-progress")
    assert dash_duo.get_logs() == []
