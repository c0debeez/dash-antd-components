from pathlib import Path

import pytest
from dash import Dash, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry.transfer import register_callbacks
from src.layouts.data_entry.transfer.layout import DEMOS
from src.utils.renderer import demo_card, demo_grid

import dash_antd_components as dac

from .component_helpers import component_props, set_component_props


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_transfer_examples_fit_two_columns_and_narrow_screens(dash_duo, locale):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"), suppress_callback_exceptions=True)
    cards = []
    for demo in DEMOS:
        card = demo_card(demo, lambda path: path, locale)
        section = component_props(card)["children"] if isinstance(card, dac.Ribbon) else card
        set_component_props(section, id=f"case-{demo.id}")
        cards.append((demo, card))
    app.layout = dac.ConfigProvider(
        html.Div(demo_grid(cards), style={"maxWidth": 1100, "padding": 16, "margin": "auto"}),
        locale="en_US" if locale == "en-us" else "zh_CN",
    )
    register_callbacks(app)
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#case-transfer-advanced .ant-transfer", timeout=30)
    driver = dash_duo.driver
    for width in (1600, 1200, 430):
        driver.set_window_size(width, 1000)
        report = driver.execute_script("""
            return {pageOverflow: document.documentElement.scrollWidth > innerWidth,
                oneWaySwitchWidth: document.querySelector('#case-transfer-one-way .ant-switch').getBoundingClientRect().width,
                examples: [...document.querySelectorAll('.usage-transfer-demo')].map(viewport => {
                    const card = viewport.closest('section').getBoundingClientRect();
                    const rect = viewport.getBoundingClientRect();
                    return {id: viewport.closest('section').id,
                        contained: rect.left >= card.left && rect.right <= card.right,
                        scrollable: viewport.clientWidth < viewport.scrollWidth,
                        clipped: viewport.clientWidth < viewport.scrollWidth && getComputedStyle(viewport).overflowX !== 'auto'};
                })};
        """)
        assert not report["pageOverflow"], report
        assert report["oneWaySwitchWidth"] < 160, report
        assert len(report["examples"]) == len(DEMOS)
        assert all(item["contained"] and not item["clipped"] for item in report["examples"]), report
        if width >= 1200:
            assert not any(item["scrollable"] for item in report["examples"]), report

    driver.set_window_size(1600, 1000)
    for demo_id in ("transfer-advanced", "transfer-custom-item"):
        transfer = driver.find_element(By.CSS_SELECTOR, f"#case-{demo_id} .ant-transfer")
        source, target = transfer.find_elements(By.CSS_SELECTOR, ".ant-transfer-section")
        initial_count = len(target.find_elements(By.CSS_SELECTOR, "li"))
        source.find_element(By.CSS_SELECTOR, "li input[type=checkbox]:not([disabled])").click()
        transfer.find_elements(By.CSS_SELECTOR, ".ant-transfer-actions button")[0].click()
        WebDriverWait(driver, 10).until(
            lambda _, target=target, initial_count=initial_count: (
                len(target.find_elements(By.CSS_SELECTOR, "li")) == initial_count + 1
            )
        )
    assert dash_duo.get_logs() == []
