import json
import socket
from pathlib import Path
from typing import cast

import pytest
from dash import Dash
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType


def test_sankey_json_tooltip_resolves_source_and_target_nodes(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Chart(
        id="chart",
        options={
            "type": "sankey",
            "data": [{"source": "访问", "target": "支付", "value": 10}],
            "tooltip": {
                "linkTitle": False,
                "linkItems": [
                    {"field": "source", "name": "来源"},
                    {"field": "target", "name": "目标"},
                    {"field": "value", "name": "数值"},
                ],
            },
            "animate": False,
        },
        style={"height": 320},
    )
    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#chart canvas", timeout=30)
    ActionChains(dash_duo.driver).move_to_element(canvas).perform()

    def tooltip_has_endpoints(driver):
        text = " ".join(element.text for element in driver.find_elements(By.CSS_SELECTOR, ".g2-tooltip"))
        return all(value in text for value in ("来源", "访问", "目标", "支付", "数值", "10"))

    WebDriverWait(dash_duo.driver, 15).until(tooltip_has_endpoints)
    assert "undefined" not in " ".join(element.text for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".g2-tooltip"))
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("reference_id", ["dac-reference-channel-target", "dac-reference-normalized-area"])
def test_generated_tooltip_series_and_responsive_canvas(dash_duo, tmp_path, dark, reference_id):
    references = json.loads((Path(__file__).parents[1] / "src/resources/chart/references.json").read_text())
    options = next(item["options"] for item in references["examples"] if item["id"] == reference_id)
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Chart(
            id="chart",
            options=cast(ChartSpecType, {**options, "animate": False}),
            responsive=True,
            style={"height": "450px", "width": "100%", "minWidth": 0},
        ),
        theme={"algorithm": "dark" if dark else "default"},
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.driver.set_window_size(1100, 850)
    dash_duo.start_server(app, port=port)
    canvas = dash_duo.wait_for_element("#chart canvas", timeout=30)
    expected = (
        ["线上", "门店", "合作伙伴", "目标"] if "target" in reference_id else ["自然搜索", "付费广告", "直接访问", "社交媒体"]
    )

    def tooltip_complete(driver):
        text = " ".join(element.text for element in driver.find_elements(By.CSS_SELECTOR, ".g2-tooltip"))
        return all(name in text for name in expected) and "undefined" not in text and "NaN" not in text

    ActionChains(dash_duo.driver).move_to_element(canvas).perform()
    WebDriverWait(dash_duo.driver, 15).until(tooltip_complete)
    text = " ".join(element.text for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".g2-tooltip"))
    if "target" in reference_id:
        month = next(row["month"] for row in options["data"] if row["month"] in text)
        values = [f"{row['revenue']:.1f}" for row in options["data"] if row["month"] == month]
        values.extend(f"{row['target']:.1f}" for row in options["children"][1]["data"] if row["month"] == month)
    else:
        quarter = next(row["quarter"] for row in options["data"] if row["quarter"] in text)
        values = [f"{row['share']}%" for row in options["data"] if row["quarter"] == quarter]
    assert all(value in text for value in values), text
    dash_duo.driver.save_screenshot(str(tmp_path / f"{reference_id}-{dark}.png"))
    for width in (390, 1100):
        dash_duo.driver.set_window_size(width, 850)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.execute_script("""
            const root = document.querySelector('#chart').getBoundingClientRect();
            const canvas = document.querySelector('#chart canvas').getBoundingClientRect();
            return Math.abs(root.width - canvas.width) < 2 &&
                Math.abs(root.height - canvas.height) < 2 &&
                document.documentElement.scrollWidth <= window.innerWidth;
        """)
        )
        canvas = dash_duo.driver.find_element(By.CSS_SELECTOR, "#chart canvas")
        ActionChains(dash_duo.driver).move_to_element(canvas).perform()
        WebDriverWait(dash_duo.driver, 15).until(tooltip_complete)
        dash_duo.driver.save_screenshot(str(tmp_path / f"{reference_id}-{dark}-{width}.png"))
    assert dash_duo.get_logs() == []
