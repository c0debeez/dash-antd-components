import pytest
from dash import Dash, html
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


@pytest.mark.parametrize("mode", ["default", "dark"])
@pytest.mark.parametrize("direction", ["ltr", "rtl"])
def test_slider_radius_and_completed_fill_do_not_leak(dash_duo, tmp_path, mode, direction):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.SliderCaptcha(id="token-radius"),
                dac.SliderCaptcha(id="square-radius", styles={"root": {"borderRadius": 0}}),
                dac.SliderCaptcha(id="custom-radius", style={"borderRadius": 14}),
                dac.SliderCaptcha(
                    id="corners-radius",
                    styles={"root": {"borderRadius": "4px 12px 8px 16px"}},
                ),
                dac.SliderCaptcha(
                    id="override-radius",
                    styles={"root": {"borderRadius": 12}, "handle": {"borderRadius": 3}},
                ),
            ],
            style={"display": "grid", "gap": 16, "width": 320, "padding": 24},
        ),
        theme={"algorithm": mode, "token": {"borderRadius": 10}},
        direction=direction,
    )
    dash_duo.start_server(app)
    driver = dash_duo.driver
    driver.set_window_size(480, 720)
    wait = WebDriverWait(driver, 15)
    dash_duo.wait_for_element("#token-radius button", timeout=30)
    ids = ["token-radius", "square-radius", "custom-radius", "corners-radius", "override-radius"]
    for component_id in ids:
        radii = driver.execute_script(
            """
            const root = document.getElementById(arguments[0]);
            const properties = ['borderTopLeftRadius', 'borderTopRightRadius',
                'borderBottomRightRadius', 'borderBottomLeftRadius'];
            return [root, root.querySelector('button')].map(node =>
                properties.map(name => getComputedStyle(node)[name]));
        """,
            component_id,
        )
        assert radii[1] == (["3px"] * 4 if component_id == "override-radius" else radii[0])
        handle = dash_duo.find_element(f"#{component_id} button")
        handle.send_keys(Keys.END)
        assert driver.execute_script(
            """
            const handle = document.querySelector('#' + arguments[0] + ' button');
            return document.activeElement === handle && getComputedStyle(handle).outlineStyle === 'none';
        """,
            component_id,
        )
        wait.until(
            lambda browser, target=component_id: browser.execute_script(
                """
            const root = document.getElementById(arguments[0]);
            const handle = root.querySelector('button');
            const box = root.getBoundingClientRect();
            const thumb = handle.getBoundingClientRect();
            const rtl = getComputedStyle(root).direction === 'rtl';
            return handle.getAttribute('aria-valuenow') === '100' &&
                Math.abs(rtl ? thumb.left - box.left : thumb.right - box.right) < 1.1;
        """,
                target,
            )
        )
        # Inspect rendered pixels: success green must not bleed around the outer thumb corners.
        leaked = driver.execute_async_script(
            """
            const [png, direction, done] = arguments;
            const image = new Image();
            image.onload = () => {
                const canvas = document.createElement('canvas');
                canvas.width = image.width; canvas.height = image.height;
                const context = canvas.getContext('2d');
                context.drawImage(image, 0, 0);
                const left = direction === 'rtl' ? 0 : image.width - 6;
                const pixels = context.getImageData(left, 0, 6, image.height).data;
                for (let i = 0; i < pixels.length; i += 4) {
                    if (pixels[i + 1] > pixels[i] + 30 && pixels[i + 1] > pixels[i + 2] + 30) {
                        done(true); return;
                    }
                }
                done(false);
            };
            image.onerror = () => done('screenshot decode failed');
            image.src = 'data:image/png;base64,' + png;
        """,
            dash_duo.find_element(f"#{component_id}").screenshot_as_base64,
            direction,
        )
        assert leaked is False, component_id
    driver.save_screenshot(str(tmp_path / f"captcha-radius-{mode}-{direction}.png"))

    # Radius and thumb width can change after mount; reset and completion must still align.
    driver.execute_script("""
        dash_clientside.set_props('custom-radius', {
            value: false,
            style: {borderRadius: 0},
            styles: {handle: {width: 56}}
        });
    """)
    wait.until(
        lambda browser: browser.execute_script("""
        const handle = document.querySelector('#custom-radius button');
        return handle.getAttribute('aria-valuenow') === '0' && getComputedStyle(handle).borderRadius === '0px';
    """)
    )
    dash_duo.find_element("#custom-radius button").send_keys(Keys.END)
    wait.until(
        lambda browser: browser.execute_script("""
        const root = document.querySelector('#custom-radius');
        const handle = root.querySelector('button').getBoundingClientRect();
        const track = root.querySelector('.dac-slider-captcha__track').getBoundingClientRect();
        const edge = getComputedStyle(root).direction === 'rtl' ? track.left : track.right;
        return Math.abs(edge - (handle.left + handle.width / 2)) < 1 && handle.width === 56;
    """)
    )
    assert dash_duo.get_logs() == []
