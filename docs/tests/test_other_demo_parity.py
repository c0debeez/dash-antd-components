from pathlib import Path
from shutil import copy

from dash import Dash, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.other import affix, app, border_beam, config_provider
from src.config import ASSETS_PATH
from src.layouts.other.affix import layout as affix_layout
from src.layouts.other.app import layout as app_layout
from src.layouts.other.border_beam import layout as border_beam_layout
from src.layouts.other.config_provider import layout as config_provider_layout
from src.layouts.other.happy_provider import layout as happy_provider_layout
from src.layouts.other.style_provider import layout as style_provider_layout

import dash_antd_components as dac

MARKDOWN = Path(__file__).resolve().parents[1] / "src/resources/markdown/other"


def test_other_demo_order_and_source():
    for page, module in (
        ("affix", affix_layout),
        ("app", app_layout),
        ("border-beam", border_beam_layout),
        ("config-provider", config_provider_layout),
        ("happy-provider", happy_provider_layout),
        ("style-provider", style_provider_layout),
    ):
        text = (MARKDOWN / f"{page}.md").read_text()
        assert all(text.count(f"<!-- demo:{demo.id} -->") == 1 for demo in module.DEMOS)

    beam = (MARKDOWN / "border-beam.md").read_text()
    assert (
        beam.index("demo:border-beam-count")
        < beam.index("demo:border-beam-items")
        < beam.index("demo:border-beam-custom-container")
    )
    config = (MARKDOWN / "config-provider.md").read_text()
    assert config.index("demo:config-provider-wave") < config.index("demo:config-provider-feedback-context")

    demos = {
        demo.id: demo
        for module in (affix_layout, app_layout, border_beam_layout, style_provider_layout, config_provider_layout)
        for demo in module.DEMOS
    }
    for demo_id, code in (
        ("affix-basic", "register_basic_offsets(app)"),
        ("affix-change", "Omit target"),
        ("app-nested", "register_feedback_pair(app"),
        ("app-dash-config", "configure_app"),
        ("border-beam-gradient", "register_gradient(app)"),
        ("config-provider-feedback-context", "register_feedback_context(app)"),
    ):
        assert code in demos[demo_id].python_source_for()
    assert "animation-play-state: paused" in demos["border-beam-hover"].javascript_source_for()
    assert "dac-other-layer-override" in demos["style-provider-layer"].javascript_source_for()


def start_demo(dash_duo, tmp_path, children, *, callbacks=None, asset=None):
    if asset:
        copy(ASSETS_PATH / "js" / asset, tmp_path)
    demo_app = Dash(__name__, assets_folder=str(tmp_path))
    demo_app.layout = html.Div(children, style={"padding": 16})
    if callbacks:
        callbacks.register_callbacks(demo_app)
    dash_duo.start_server(demo_app)
    return dash_duo.driver, WebDriverWait(dash_duo.driver, 8)


def test_affix_tracks_document_scroller(dash_duo, tmp_path):
    driver, wait = start_demo(
        dash_duo,
        tmp_path,
        html.Div(
            [
                affix_layout.basic(),
                affix_layout.change_callback(),
                affix_layout.dynamic_offset(),
                affix_layout.scroll_container(),
                html.Div(style={"height": 1000}),
            ],
            id="content-scroll",
            style={"height": 280, "overflowY": "auto", "marginTop": 30},
        ),
        callbacks=affix,
    )
    top = dash_duo.wait_for_element("#affix-basic-top-button")
    bottom = dash_duo.wait_for_element("#affix-basic-bottom-button")
    top.click()
    bottom.click()

    driver.execute_script("document.querySelector('#content-scroll').scrollTop = 530")
    wait.until(lambda d: d.find_element(By.ID, "affix-change-observer").get_attribute("data-affixed") == "true")
    assert driver.execute_script("return window.scrollY") == 0

    def offset(button, edge):
        return driver.execute_script(
            """
            const fixed = arguments[0].closest('.ant-affix');
            if (!fixed) return null;
            const container = document.querySelector('#content-scroll').getBoundingClientRect();
            const rect = fixed.getBoundingClientRect();
            return arguments[1] === 'top' ? rect.top - container.top : container.bottom - rect.bottom;
            """,
            button,
            edge,
        )

    wait.until(lambda _: offset(top, "top") == 110)
    driver.execute_script("document.querySelector('#content-scroll').scrollTop = 0")
    wait.until(lambda d: not d.find_element(By.ID, "affix-change-observer").get_attribute("data-affixed"))
    wait.until(lambda _: offset(bottom, "bottom") == 110)
    assert not dash_duo.get_logs()


def test_border_beam_animation_items_and_stops(dash_duo, tmp_path):
    driver, wait = start_demo(
        dash_duo,
        tmp_path,
        [demo.layout() for demo in border_beam_layout.DEMOS],
        callbacks=border_beam,
        asset="other-border-beam-parity.js",
    )
    beam = dash_duo.wait_for_element("#border-beam-hover-host > .ant-border-beam")
    host = driver.find_element(By.ID, "border-beam-hover-host")

    def play_state():
        return driver.execute_script("return getComputedStyle(arguments[0], '::before').animationPlayState", beam)

    wait.until(lambda _: play_state() == "paused")
    ActionChains(driver).move_to_element(host).perform()
    wait.until(lambda _: play_state() == "running")
    ActionChains(driver).move_to_element(driver.find_element(By.ID, "border-beam-items-preview")).perform()
    wait.until(lambda _: play_state() == "paused")
    assert driver.execute_script(
        """
        return [...document.querySelectorAll('#border-beam-items-preview > .ant-border-beam')]
            .map(beam => [getComputedStyle(beam).paddingTop, getComputedStyle(beam, '::before').width]);
        """
    ) == [["2px", "80px"], ["3px", "160px"]]

    driver.find_element(By.CSS_SELECTOR, "#border-beam-palette label:nth-child(2)").click()
    dash_duo.wait_for_contains_text("#border-beam-gradient-stops", "#ff4d4f · 49%")
    gradient_image = driver.execute_script(
        "return getComputedStyle(document.querySelector('#border-beam-gradient-preview > .ant-border-beam'), "
        "'::before').backgroundImage"
    )
    assert "rgb(255, 77, 79)" in gradient_image
    assert driver.execute_script(
        """
        const host = document.querySelector('#border-beam-line-width-host');
        return [getComputedStyle(host).borderTopWidth, getComputedStyle(host.querySelector('.ant-border-beam')).paddingTop];
        """
    ) == ["3px", "3px"]
    assert not dash_duo.get_logs()


def test_style_provider_compares_generated_rules_under_layered_root(dash_duo, tmp_path):
    driver, wait = start_demo(
        dash_duo,
        tmp_path,
        dac.StyleProvider(
            [style_provider_layout.cascade_layer(), style_provider_layout.transformers()],
            layer=True,
        ),
        asset="other-style-provider-parity.js",
    )
    wait.until(EC.presence_of_element_located((By.ID, "dac-other-transform-on-button")))
    assert driver.execute_script(
        """
        return ['off', 'on'].map(branch =>
            getComputedStyle(document.querySelector('#dac-other-layer-' + branch + '-button')).backgroundColor);
        """
    ) == ["rgb(22, 119, 255)", "rgb(8, 127, 91)"]
    before, after = driver.execute_script(
        """
        return ['off', 'on'].map(branch =>
            [...document.querySelectorAll('style[data-css-hash]')]
                .map(style => style.textContent)
                .find(css => css.includes('.dac-other-transform-' + branch + '-color-picker-clear') &&
                    css.includes('rotate(-45deg)')));
        """
    )
    assert ":where(" in before and "width:40px" in before
    assert ":where(" not in after and "width:2.5rem" in after
    assert not dash_duo.get_logs()


def test_app_feedback_uses_each_app_instance(dash_duo, tmp_path):
    driver, wait = start_demo(
        dash_duo,
        tmp_path,
        [app_layout.basic(), app_layout.hooks_config(), app_layout.nested(), app_layout.dash_config()],
        callbacks=app,
    )
    dash_duo.wait_for_element("#app-basic-modal").click()
    warning = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-modal-confirm-warning")))
    warning.find_element(By.CSS_SELECTOR, ".ant-modal-confirm-btns button").click()
    wait.until(EC.invisibility_of_element(warning))
    driver.find_element(By.ID, "app-basic-notification").click()
    dash_duo.wait_for_contains_text(".ant-notification-topLeft", "来自 App 的通知")
    driver.find_element(By.CSS_SELECTOR, ".ant-notification-topLeft .ant-notification-notice-close").click()

    driver.find_element(By.ID, "app-nested-outer-notification").click()
    driver.find_element(By.ID, "app-nested-inner-notification").click()
    dash_duo.wait_for_contains_text(".ant-notification-topRight", "外层 App")
    dash_duo.wait_for_contains_text(".ant-notification-bottomLeft", "内嵌 App")
    for placement in ("topRight", "bottomLeft"):
        selector = f".ant-notification-{placement} .ant-notification-notice-close"
        driver.find_element(By.CSS_SELECTOR, selector).click()
        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, selector)))

    driver.find_element(By.ID, "app-dash-placement").click()
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".ant-select-dropdown [title='右下角']"))).click()
    driver.find_element(By.ID, "app-dash-notification").click()
    dash_duo.wait_for_contains_text(".ant-notification-bottomRight", "配置后的通知")

    def messages():
        return driver.execute_script(
            """
            return [...document.querySelectorAll('.ant-message-notice-title')]
                .filter(el => el.getClientRects().length)
                .map(el => el.textContent);
            """
        )

    outer = driver.find_element(By.ID, "app-nested-outer-message")
    inner = driver.find_element(By.ID, "app-nested-inner-message")
    outer.click()
    wait.until(lambda _: messages() == ["#1"])
    outer.click()
    wait.until(lambda _: sorted(messages()) == ["#1", "#2"])
    inner.click()
    wait.until(lambda _: sorted(messages()) == ["#1", "#1", "#2"])
    inner.click()
    wait.until(lambda _: sorted(messages()) == ["#1", "#2", "#2"])
    assert not dash_duo.get_logs()


def test_config_provider_feedback_inherits_context(dash_duo, tmp_path):
    driver, wait = start_demo(
        dash_duo,
        tmp_path,
        [demo.layout() for demo in config_provider_layout.DEMOS if demo.id != "config-provider-wave"],
        callbacks=config_provider,
    )
    dash_duo.wait_for_element("#config-provider-feedback-message").click()
    message = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-message-info")))
    assert message.find_element(By.CSS_SELECTOR, ".anticon").value_of_css_property("color") == "rgba(118, 40, 182, 1)"
    driver.find_element(By.ID, "config-provider-feedback-notification").click()
    notice = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-notification-notice-info")))
    assert notice.find_element(By.CSS_SELECTOR, ".anticon-info-circle").value_of_css_property("color") == "rgba(118, 40, 182, 1)"
    notice.find_element(By.CSS_SELECTOR, ".ant-notification-notice-close").click()
    wait.until(EC.invisibility_of_element(notice))
    driver.find_element(By.ID, "config-provider-feedback-confirm").click()
    confirm = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-modal-confirm")))
    cancel, ok = confirm.find_elements(By.CSS_SELECTOR, ".ant-modal-confirm-btns button")
    assert "ant-btn-sm" in (ok.get_attribute("class") or "")
    assert ok.value_of_css_property("background-color") == "rgba(118, 40, 182, 1)"
    assert cancel.text.replace(" ", "") == "取消"
    cancel.click()
    wait.until(EC.invisibility_of_element(confirm))

    driver.find_elements(By.CSS_SELECTOR, "#config-provider-direction-control label")[1].click()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".ant-pagination-rtl")))
    driver.find_element(By.ID, "config-provider-direction-cascader").click()
    wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                ".ant-cascader-dropdown-rtl:is(.ant-select-dropdown-placement-bottomRight, "
                ".ant-select-dropdown-placement-topRight)",
            )
        )
    )
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()
    driver.find_element(By.ID, "config-provider-locale-open").click()
    confirm = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-modal-confirm")))
    cancel = confirm.find_element(By.CSS_SELECTOR, ".ant-modal-confirm-btns button")
    assert cancel.text.replace(" ", "") == "取消"
    cancel.click()
    wait.until(EC.invisibility_of_element(confirm))

    locale_select = driver.find_element(By.ID, "config-provider-locale-control")
    locale_select.click()
    locale_select.send_keys("en_US")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".ant-select-dropdown [title$='en_US']"))).click()
    driver.find_element(By.ID, "config-provider-locale-open").click()
    confirm = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-modal-confirm")))
    assert confirm.find_element(By.CSS_SELECTOR, ".ant-modal-confirm-btns button").text == "Cancel"
    assert not dash_duo.get_logs()
