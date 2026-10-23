from pathlib import Path

import pytest
from dash import Dash, html
from dash.development.base_component import Component
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from src.api.services.llm_fixtures import prerecorded_response
from src.layouts.extensions.infographic.layout import DEMOS, INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN

import dash_antd_components as dac

from .component_helpers import component_props, set_component_props


def descendants(node):
    if isinstance(node, Component):
        yield node
        yield from descendants(getattr(node, "children", None))
    elif isinstance(node, (list, tuple)):
        for child in node:
            yield from descendants(child)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("mode", ["default", "dark"])
def test_infographic_titles_stay_on_one_line_above_items(dash_duo, locale, mode):
    examples = []
    for demo in DEMOS:
        component = next(node for node in descendants(demo.layout_for(locale)) if isinstance(node, dac.Infographic))
        assert "usage-infographic-demo" in component_props(component)["className"]
        if demo.id == "infographic-llm-generation":
            prompt = INFOGRAPHIC_LLM_PROMPT_EN if locale == "en-us" else INFOGRAPHIC_LLM_PROMPT
            set_component_props(
                component,
                options=(
                    prerecorded_response("infographic", prompt).removeprefix("```infographic\n").removesuffix("```").strip()
                ),
            )
        set_component_props(component, id=demo.id, style={**component_props(component)["style"], "width": "100%"})
        if component_props(component)["style"]["height"] == "100%":
            component_props(component)["style"]["height"] = 560
        examples.append(component)
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"))
    app.layout = dac.ConfigProvider(html.Div(examples, style={"width": "100%"}), theme={"algorithm": mode})
    dash_duo.start_server(app)
    dash_duo.wait_for_element('[data-element-type="title"] > span', timeout=30)
    dash_duo.driver.execute_async_script("document.fonts.ready.then(arguments[0]);")
    for width in (1200, 430):
        dash_duo.driver.set_window_size(width, 1000)

        def layout_is_valid():
            return dash_duo.driver.execute_script("""
                return [...document.querySelectorAll('.usage-infographic-demo')].map(root => {
                    const title = root.querySelector('[data-element-type="title"] > span');
                    const items = root.querySelector('[data-element-type="items-group"]');
                    if (!title || !items) return {id: root.id, valid: false};
                    const range = document.createRange();
                    range.selectNodeContents(title);
                    const rect = range.getBoundingClientRect();
                    const lines = new Set([...range.getClientRects()].map(rect => Math.round(rect.top)));
                    const content = items.getBoundingClientRect();
                    const svg = root.querySelector('svg').getBoundingClientRect();
                    return {id: root.id, valid: lines.size === 1 && rect.bottom <= content.top + 1
                        && rect.left >= svg.left - 2 && rect.right <= svg.right + 2,
                        lines: lines.size, titleBottom: rect.bottom, itemTop: content.top};
                });
            """)

        try:
            WebDriverWait(dash_duo.driver, 30).until(
                lambda _: len(layout_is_valid()) == len(DEMOS) and all(row["valid"] for row in layout_is_valid())
            )
        except TimeoutException:
            pytest.fail(str(layout_is_valid()))
    assert dash_duo.get_logs() == []
