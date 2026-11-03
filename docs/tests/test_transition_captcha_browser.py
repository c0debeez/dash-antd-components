import json
import socket

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def wait_js(dash_duo, script):
    WebDriverWait(dash_duo.driver, 15).until(lambda driver: driver.execute_script(script))


def test_slider_captcha_pointer_keyboard_form_and_reset(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.SliderCaptcha(id="captcha"),
                        name="captcha",
                        rules=[{"type": "enum", "enum": [True], "message": "Confirm"}],
                    ),
                    dac.Button("Submit", id="submit", htmlType="submit"),
                    dac.Button("Reset", id="reset", htmlType="reset"),
                ],
                id="form",
                initialValues={"captcha": False},
                style={"width": 320},
            ),
            html.Pre(id="result"),
            html.Pre(id="events"),
        ]
    )

    @app.callback(Output("result", "children"), Input("form", "values"))
    def values(value):
        return json.dumps(value)

    @app.callback(Output("events", "children"), Input("captcha", "n_success"))
    def events(value):
        return str(value or 0)

    dash_duo.start_server(app)
    handle = dash_duo.wait_for_element("#captcha button", timeout=30)
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(60, 0).release().perform()
    wait_js(dash_duo, 'return document.querySelector("#captcha button").getAttribute("aria-valuenow") === "0"')
    wait_js(
        dash_duo,
        'const root = document.querySelector("#captcha"); '
        'return Math.abs(root.querySelector("button").getBoundingClientRect().left - root.getBoundingClientRect().left) < 2',
    )
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(290, 0).release().perform()
    dash_duo.wait_for_text_to_equal("#events", "1")
    dash_duo.find_element("#submit").click()
    dash_duo.wait_for_text_to_equal("#result", '{"captcha": true}')
    dash_duo.driver.execute_script('dash_clientside.set_props("form", {fields: [{name: ["captcha"], value: false}]});')
    wait_js(dash_duo, 'return document.querySelector("#captcha button").getAttribute("aria-valuenow") === "0"')
    dash_duo.find_element("#captcha button").send_keys(Keys.END)
    dash_duo.wait_for_text_to_equal("#events", "2")
    dash_duo.find_element("#reset").click()
    wait_js(dash_duo, 'return document.querySelector("#captcha button").getAttribute("aria-valuenow") === "0"')
    dash_duo.driver.execute_script('dash_clientside.set_props("captcha", {disabled: true});')
    wait_js(dash_duo, 'return document.querySelector("#captcha button").disabled')
    assert dash_duo.get_logs() == []


def test_presence_collapse_reverse_and_unmount(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Transition(dac.Input(id="retained", value="keep"), id="presence", effect="scale", duration=80),
            dac.Transition(
                html.Div("Content", id="body", style={"height": 100}),
                id="collapse",
                mode="collapse",
                duration=80,
                unmountOnExit=True,
            ),
            html.Pre(id="completed"),
        ]
    )

    @app.callback(Output("completed", "children"), Input("presence", "n_complete"))
    def completed(value):
        return str(value or 0)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#retained", timeout=30)
    dash_duo.driver.execute_script(
        'dash_clientside.set_props("presence", {visible: false}); dash_clientside.set_props("collapse", {visible: false});'
    )
    wait_js(dash_duo, 'return document.querySelector("#presence").hidden && !document.querySelector("#body")')
    assert dash_duo.find_element("#retained").get_attribute("value") == "keep"
    dash_duo.driver.execute_script(
        'dash_clientside.set_props("presence", {visible: true}); dash_clientside.set_props("collapse", {visible: true});'
    )
    dash_duo.wait_for_text_to_equal("#completed", "2")
    wait_js(dash_duo, 'return document.querySelector("#body") && !document.querySelector("#collapse").hidden')
    dash_duo.driver.execute_script(
        'dash_clientside.set_props("presence", {visible: false}); '
        'setTimeout(() => dash_clientside.set_props("presence", {visible: true}), 20);'
    )
    dash_duo.wait_for_text_to_equal("#completed", "3")
    wait_js(dash_duo, 'return getComputedStyle(document.querySelector("#presence > div")).opacity === "1"')
    assert dash_duo.get_logs() == []


def test_view_transition_flushes_dash_updates_before_snapshot(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Transition(dac.Switch(id="switch"), id="view", mode="view", effect="circular", duration=100),
            html.Div("Before", id="target"),
            dac.Fragment(id="tokens", tokenKeys=["colorBgContainer"]),
            html.Pre(id="theme"),
        ],
        id="provider",
        theme={"algorithm": "default", "token": {"colorPrimary": "#123456"}},
    )

    @app.callback(Output("theme", "children"), Input("tokens", "theme"))
    def theme(value):
        return value

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#switch", timeout=30)
    dash_duo.driver.execute_script("""
        window.snapshot = null;
        window.originalTransition = document.startViewTransition.bind(document);
        document.startViewTransition = function(update) {
            return window.originalTransition(() => {
                update();
                window.snapshot = document.querySelector('#target').textContent;
            });
        };
    """)
    result = dash_duo.driver.execute_async_script("""
        const done = arguments[arguments.length - 1];
        dash_antd_components.runTransition('view', () => {
            dash_clientside.set_props('target', {children: 'After'});
            dash_clientside.set_props('provider', {theme: {algorithm: 'dark', token: {colorPrimary: '#123456'}}});
        }).then(() => done(window.snapshot), e => done(String(e)));
    """)
    assert result == "After"
    dash_duo.wait_for_text_to_equal("#theme", "dark")
    assert not dash_duo.driver.execute_script('return document.documentElement.hasAttribute("data-dac-view-transition")')
    dash_duo.driver.execute_script("document.startViewTransition = undefined;")
    result = dash_duo.driver.execute_async_script("""
        const done = arguments[arguments.length - 1];
        dash_antd_components.runTransition('view', () => dash_clientside.set_props('target', {children: 'Fallback'}))
            .then(() => done(document.querySelector('#target').textContent), e => done(String(e)));
    """)
    assert result == "Fallback"
    result = dash_duo.driver.execute_async_script("""
        const done = arguments[arguments.length - 1];
        document.startViewTransition = window.originalTransition;
        dash_antd_components.runTransition('view', () => { throw 0; })
            .then(() => done('unexpected success'), e => done(e));
    """)
    assert result == 0
    assert not dash_duo.driver.execute_script('return document.documentElement.hasAttribute("data-dac-view-transition")')
    result = dash_duo.driver.execute_async_script("""
        const done = arguments[arguments.length - 1];
        Promise.all([
            dash_antd_components.runTransition('view', () => dash_clientside.set_props('target', {children: 'First'})),
            dash_antd_components.runTransition('view', () => dash_clientside.set_props('target', {children: 'Last'}))
        ]).then(() => done(document.querySelector('#target').textContent), e => done(String(e)));
    """)
    assert result == "Last"
    assert dash_duo.get_logs() == []


def test_slider_mobile_touch_rtl_and_reduced_motion(dash_duo, tmp_path):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.SliderCaptcha(id="touch-captcha", dir="rtl", style={"width": "100%"}),
                dac.Transition(html.Div("Motion", style={"height": 120}), id="motion", duration=10000),
            ],
            style={"padding": 16, "background": "#141414", "minHeight": "100vh"},
        ),
        theme={"algorithm": "dark"},
    )
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(390, 720)
    handle = dash_duo.wait_for_element("#touch-captcha button", timeout=30)
    dash_duo.driver.execute_cdp_cmd("Emulation.setTouchEmulationEnabled", {"enabled": True})
    rect = handle.rect
    x, y = rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2

    def touch(kind, position):
        points = [] if kind in ("touchEnd", "touchCancel") else [{"x": position, "y": y}]
        dash_duo.driver.execute_cdp_cmd("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

    touch("touchStart", x)
    touch("touchMove", x - 60)
    touch("touchCancel", x - 60)
    wait_js(dash_duo, 'return document.querySelector("#touch-captcha button").getAttribute("aria-valuenow") === "0"')
    wait_js(
        dash_duo,
        'const root = document.querySelector("#touch-captcha"); '
        'return Math.abs(root.querySelector("button").getBoundingClientRect().right - root.getBoundingClientRect().right) < 2',
    )
    touch("touchStart", x)
    touch("touchMove", 20)
    touch("touchEnd", 20)
    wait_js(dash_duo, 'return document.querySelector("#touch-captcha button").getAttribute("aria-valuenow") === "100"')
    dash_duo.driver.execute_script('dash_clientside.set_props("touch-captcha", {value: false});')
    wait_js(dash_duo, 'return document.querySelector("#touch-captcha button").getAttribute("aria-valuenow") === "0"')
    handle.send_keys(Keys.ARROW_LEFT)
    wait_js(dash_duo, 'return document.querySelector("#touch-captcha button").getAttribute("aria-valuenow") === "10"')
    handle.send_keys(Keys.ESCAPE)
    dash_duo.driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]}
    )
    dash_duo.driver.execute_script('dash_clientside.set_props("motion", {visible: false});')
    WebDriverWait(dash_duo.driver, 2).until(
        lambda driver: driver.execute_script('return document.querySelector("#motion").hidden')
    )
    assert dash_duo.driver.execute_script("return document.documentElement.scrollWidth <= innerWidth")
    dash_duo.driver.save_screenshot(str(tmp_path / "slider-mobile-dark.png"))
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("host_mode", ["light", "dark"])
def test_documented_transition_controls_share_existing_theme_state(dash_duo, tmp_path, host_mode):
    from src.callbacks.extensions.transition import register_callbacks
    from src.layouts.extensions.transition.layout import DEMOS
    from src.utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Flex([demo.layout() for demo in DEMOS], vertical=True, gap="middle"),
        theme=DOCS_DARK_THEME if host_mode == "dark" else DOCS_LIGHT_THEME,
    )
    app.enable_dev_tools(dev_tools_props_check=True, dev_tools_ui=False)
    register_callbacks(app)
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1280, 900)
    dash_duo.wait_for_element("#transition-theme-switch", timeout=30).click()
    wait_js(dash_duo, 'return document.querySelector("#transition-theme-switch").getAttribute("aria-checked") === "true"')
    wait_js(
        dash_duo,
        'return getComputedStyle(document.querySelector("#transition-theme .ant-card")).backgroundColor === "rgb(20, 20, 20)"',
    )
    wait_js(dash_duo, 'return !document.documentElement.hasAttribute("data-dac-view-transition")')
    dash_duo.find_element("#transition-theme-button").click()
    wait_js(
        dash_duo,
        'return getComputedStyle(document.querySelector("#transition-theme .ant-card")).backgroundColor === "rgb(255, 255, 255)"',
    )
    wait_js(dash_duo, 'return !document.documentElement.hasAttribute("data-dac-view-transition")')
    dash_duo.driver.save_screenshot(str(tmp_path / "transition-desktop.png"))
    dash_duo.find_element("#transition-theme-button").click()
    wait_js(dash_duo, 'return !document.documentElement.hasAttribute("data-dac-view-transition")')
    dash_duo.find_element("#transition-theme-switch").click()
    wait_js(dash_duo, 'return document.querySelector("#transition-theme-switch").getAttribute("aria-checked") === "false"')
    wait_js(
        dash_duo,
        'return getComputedStyle(document.querySelector("#transition-theme .ant-card")).backgroundColor === "rgb(255, 255, 255)"',
    )
    wait_js(dash_duo, 'return !document.documentElement.hasAttribute("data-dac-view-transition")')
    assert dash_duo.get_logs() == []


def test_real_docs_theme_snapshots_are_settled_and_isolated(dash_duo, tmp_path):
    from src import create_app

    app = create_app({"TESTING": True})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    driver = dash_duo.driver
    driver.set_window_size(1440, 1000)
    driver.get(f"{dash_duo.server_url}/components/transition")
    dash_duo.wait_for_element("#transition-theme-switch", timeout=30)
    driver.execute_script("""
        window.themeSnapshots = [];
        const nativeStart = document.startViewTransition.bind(document);
        document.startViewTransition = update => {
            const transition = nativeStart(update);
            transition.ready.then(() => {
                const card = document.querySelector('#transition-theme .ant-card');
                const input = card.querySelector('input');
                window.themeSnapshots.push({
                    card: getComputedStyle(card).backgroundColor,
                    input: getComputedStyle(input).backgroundColor,
                    text: getComputedStyle(input).color,
                    hostInput: getComputedStyle(document.querySelector('#transition-collapse input')).backgroundColor,
                    hostPage: getComputedStyle(document.querySelector('#content-scroll')).backgroundColor,
                    hostDark: document.documentElement.classList.contains('dark'),
                    cssTransitions: document.getAnimations().filter(a => a instanceof CSSTransition).length
                });
            }).catch(() => {});
            return transition;
        };
        window.hostNativeAnimate = document.documentElement.animate.bind(document.documentElement);
        document.documentElement.animate = (frames, options) => {
            const animation = window.hostNativeAnimate(frames, options);
            if (options.pseudoElement) {
                animation.pause();
                animation.currentTime = options.duration / 2;
                window.hostThemeAnimation = animation;
            }
            return animation;
        };
    """)
    for mode in ("dark", "light", "dark"):
        previous_snapshots = driver.execute_script("return window.themeSnapshots.length")
        driver.execute_script(
            """
            localStorage.theme = arguments[0];
            dash_clientside.set_props('preferences', {data: {theme: arguments[0], locale: 'zh-cn'}});
        """,
            mode,
        )
        wait_js(dash_duo, f"return document.documentElement.classList.contains('{mode}')")
        expected = "rgb(22, 27, 34)" if mode == "dark" else "rgb(255, 255, 255)"
        wait_js(
            dash_duo,
            f"""
            return getComputedStyle(document.querySelector('#transition-collapse input')).backgroundColor === '{expected}';
        """,
        )
        wait_js(dash_duo, "return !!window.hostThemeAnimation")
        driver.save_screenshot(str(tmp_path / f"host-theme-midpoint-{mode}.png"))
        driver.execute_script("window.hostThemeAnimation.play(); window.hostThemeAnimation = null;")
        wait_js(dash_duo, "return !document.documentElement.hasAttribute('data-dac-view-transition')")
        assert driver.execute_script("return window.themeSnapshots.length") == previous_snapshots + 1
        snapshot = driver.execute_script("return window.themeSnapshots.at(-1)")
        assert snapshot["hostDark"] == (mode == "dark")
        assert snapshot["hostInput"] == expected
        assert snapshot["hostPage"] == ("rgb(13, 17, 23)" if mode == "dark" else "rgb(255, 255, 255)")
        assert snapshot["cssTransitions"] == 0
        assert (
            driver.execute_script("""
            return getComputedStyle(document.querySelector('#transition-theme .ant-card')).backgroundColor;
        """)
            == "rgb(255, 255, 255)"
        )

    driver.execute_script("""
        window.themeSnapshots = [];
        document.documentElement.animate = window.hostNativeAnimate;
    """)

    # Fragment/state synchronization is not a user click and must not start a snapshot.
    driver.execute_script("dash_clientside.set_props('transition-theme-switch', {checked: true});")
    wait_js(dash_duo, "return document.querySelector('#transition-theme-switch').getAttribute('aria-checked') === 'true'")
    driver.execute_script("dash_clientside.set_props('transition-theme-switch', {checked: false});")
    wait_js(dash_duo, "return document.querySelector('#transition-theme-switch').getAttribute('aria-checked') === 'false'")
    assert driver.execute_script("return window.themeSnapshots.length") == 0

    # Pause the actual root animation midway to inspect its snapshot, not just the final frame.
    driver.execute_script("""
        const nativeAnimate = document.documentElement.animate.bind(document.documentElement);
        document.documentElement.animate = (frames, options) => {
            const animation = nativeAnimate(frames, options);
            if (options.pseudoElement) {
                animation.pause();
                animation.currentTime = options.duration / 2;
                window.pausedThemeAnimation = animation;
            }
            return animation;
        };
    """)
    for count, color in ((1, "rgb(20, 20, 20)"), (2, "rgb(255, 255, 255)")):
        dash_duo.find_element("#transition-theme-switch").click()
        wait_js(dash_duo, f"return window.themeSnapshots.length === {count} && !!window.pausedThemeAnimation")
        snapshot = driver.execute_script("return window.themeSnapshots.at(-1)")
        assert snapshot["card"] == color
        assert snapshot["input"] == color
        assert snapshot["cssTransitions"] == 0
        driver.save_screenshot(str(tmp_path / f"docs-theme-midpoint-{count}.png"))
        driver.execute_script("window.pausedThemeAnimation.play(); window.pausedThemeAnimation = null;")
        wait_js(dash_duo, "return !document.documentElement.hasAttribute('data-dac-view-transition')")
        assert (
            driver.execute_script("""
            return getComputedStyle(document.querySelector('#transition-theme input')).transitionDuration;
        """)
            != "0s"
        )

    snapshot_count = driver.execute_script("return window.themeSnapshots.length")
    driver.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    driver.execute_script("""
        localStorage.removeItem('theme');
        dash_clientside.set_props('preferences', {data: {theme: 'system', locale: 'zh-cn'}});
    """)
    wait_js(dash_duo, "return document.documentElement.classList.contains('light')")
    driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia",
        {
            "features": [
                {"name": "prefers-reduced-motion", "value": "reduce"},
                {"name": "prefers-color-scheme", "value": "dark"},
            ]
        },
    )
    wait_js(dash_duo, "return document.documentElement.classList.contains('dark')")
    assert driver.execute_script("return window.themeSnapshots.length") == snapshot_count
    driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia", {"features": [{"name": "prefers-color-scheme", "value": "dark"}]}
    )
    driver.execute_script("""
        document.startViewTransition = undefined;
        localStorage.theme = 'light';
        dash_clientside.set_props('preferences', {data: {theme: 'light', locale: 'zh-cn'}});
    """)
    wait_js(dash_duo, "return document.documentElement.classList.contains('light')")
    assert driver.execute_script("return window.themeSnapshots.length") == snapshot_count
    assert dash_duo.get_logs() == []
