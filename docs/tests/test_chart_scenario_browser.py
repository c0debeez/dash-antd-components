"""Generated chart specs replace previous coordinate systems and compound marks."""

import socket
from typing import cast

import pytest
from dash import Dash
from selenium.webdriver.support.ui import WebDriverWait
from src.api.services.llm_fixtures import prerecorded_response
from src.utils.demo_prompts import OPENAI_PROMPT_SCENARIOS

import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_generated_boxplot_and_scenario_switches_render_marks(dash_duo, tmp_path, locale):
    def options(scenario):
        prompt = OPENAI_PROMPT_SCENARIOS[scenario][locale]["prompt"]
        return {**prerecorded_response("chart", prompt), "animate": False}

    app = Dash(__name__)
    app.layout = dac.Chart(
        id="scenario-chart",
        options=cast(ChartSpecType, options("delivery-boxplot")),
        responsive=True,
        export={"format": "png", "filename": "scenario-chart"},
        style={"height": 450, "width": "100%"},
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.driver.set_window_size(1100, 750)
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#scenario-chart canvas", timeout=30)
    driver = dash_duo.driver
    count_marks = """
        const canvas=document.querySelector('#scenario-chart canvas');
        if (!canvas || !canvas.width) return 0;
        const x=Math.floor(canvas.width*.15), y=Math.floor(canvas.height*.25);
        const pixels=canvas.getContext('2d').getImageData(x,y,Math.floor(canvas.width*.7),Math.floor(canvas.height*.55)).data;
        let count=0;
        for(let i=0;i<pixels.length;i+=4) {
            const color=pixels.slice(i,i+3);
            if(pixels[i+3]>0 && Math.max(...color)-Math.min(...color)>20) count++;
        }
        return count;
    """
    snapshots = {}
    for index, scenario in enumerate(
        [
            "delivery-boxplot",
            "market-share",
            "delivery-boxplot",
            "product-radar",
            "delivery-boxplot",
            "revenue-target",
            "customer-growth",
            "regional-ranking",
            "conversion-flow",
            "portfolio-treemap",
            "traffic-composition",
            "delivery-boxplot",
            "market-share",
            "revenue-target",
            "service-heatmap",
            "market-share",
            "revenue-target",
        ]
    ):
        if index:
            before = driver.execute_script("return document.querySelector('#scenario-chart canvas').toDataURL()")
            driver.execute_script("dash_clientside.set_props('scenario-chart', {options:arguments[0]})", options(scenario))
            WebDriverWait(driver, 15).until(
                lambda browser, before=before: (
                    browser.execute_script("return document.querySelector('#scenario-chart canvas').toDataURL()") != before
                )
            )
        try:
            WebDriverWait(driver, 15).until(lambda browser: browser.execute_script(count_marks) > 500)
            last = [None]

            def stable(browser, last=last):
                current = browser.execute_script("return document.querySelector('#scenario-chart canvas').toDataURL()")
                previous, last[0] = last[0], current
                return current if current == previous else False

            snapshot = WebDriverWait(driver, 15, poll_frequency=0.15).until(stable)
        finally:
            driver.save_screenshot(str(tmp_path / f"{index}-{scenario}.png"))
        if scenario in snapshots:
            assert snapshot == snapshots[scenario], f"{scenario} retained a previous chart's configuration"
        snapshots[scenario] = snapshot
        assert dash_duo.get_logs() == []

    driver.execute_async_script(
        """
        const specs=arguments[0], done=arguments[arguments.length-1];
        specs.forEach((spec,index)=>setTimeout(()=>{
            dash_clientside.set_props('scenario-chart',{options:spec});
            if(index===specs.length-1) requestAnimationFrame(()=>requestAnimationFrame(()=>done()));
        },index*10));
        """,
        [options(scenario) for scenario in ("market-share", "product-radar", "delivery-boxplot", "revenue-target")],
    )
    WebDriverWait(driver, 15).until(
        lambda browser: (
            browser.execute_script("return document.querySelector('#scenario-chart canvas').toDataURL()")
            == snapshots["revenue-target"]
        )
    )
    driver.execute_script("""
        window.__scenarioExport = null;
        const originalClick = HTMLAnchorElement.prototype.click;
        HTMLAnchorElement.prototype.click = function () {
            if(this.download === 'scenario-chart.png') window.__scenarioExport = this.href;
            return originalClick.call(this);
        };
    """)
    dash_duo.find_element("#scenario-chart .dac-image-export-button").click()
    exported = WebDriverWait(driver, 15).until(lambda browser: browser.execute_script("return window.__scenarioExport"))
    assert exported.startswith("data:image/png;base64,")
    driver.set_window_size(390, 750)
    WebDriverWait(driver, 15).until(
        lambda browser: browser.execute_script("""
        const root=document.getElementById('scenario-chart').getBoundingClientRect();
        const canvas=document.querySelector('#scenario-chart canvas').getBoundingClientRect();
        return Math.abs(root.width-canvas.width)<2 && canvas.right<=innerWidth;
    """)
    )
    assert driver.execute_script(count_marks) > 500
    driver.save_screenshot(str(tmp_path / "mobile.png"))
    assert dash_duo.get_logs() == []
