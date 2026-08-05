from __future__ import annotations

import re
from pathlib import Path

from dash.development.base_component import Component
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac

from docs import create_app
from docs.examples.data_display.statistic import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-display" / "statistic.md"
STATISTIC_FRAGMENT = ROOT / "src" / "components" / "fragments" / "Statistic.tsx"
TIMER_FRAGMENT = ROOT / "src" / "components" / "fragments" / "StatisticTimer.tsx"
DEMO_DIRECTIVE = re.compile(r"<!-- demo:([a-z0-9-]+) -->")

EXPECTED_DEMO_IDS = [
    "statistic-basic",
    "statistic-unit",
    "statistic-card",
    "statistic-animated",
    "statistic-formatter",
    "statistic-timer",
    "statistic-component-token",
    "statistic-style-class",
    "statistic-dash-state",
]


def test_statistic_page_covers_current_official_examples_and_dash_state():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert [demo.id for demo in DEMOS] == EXPECTED_DEMO_IDS
    assert DEMO_DIRECTIVE.findall(markdown) == EXPECTED_DEMO_IDS
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.statistic.block-1 -->" in markdown
    assert "<!-- i18n:document.statistic.block-2 -->" in markdown
    assert "<!-- api:Statistic,StatisticTimer -->" in markdown


def test_statistic_examples_construct_as_dash_components():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    assert next(demo for demo in DEMOS if demo.id == "statistic-timer").wide


def test_statistic_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "precision=2" in by_id["statistic-basic"].python_source
    assert 'icon="LikeOutlined"' in by_id["statistic-unit"].python_source
    assert "value=dac.CountUp(" in by_id["statistic-animated"].python_source
    assert "formatter=" not in by_id["statistic-animated"].python_source
    assert '"function": "statistic.countUpFormatter"' in by_id["statistic-formatter"].python_source
    assert 'type: "CountUp"' in by_id["statistic-formatter"].javascript_source
    assert 'variant="borderless"' in by_id["statistic-card"].python_source
    assert 'type="countdown"' in by_id["statistic-timer"].python_source
    assert 'type="countup"' in by_id["statistic-timer"].python_source
    assert 'format="HH:mm:ss:SSS"' in by_id["statistic-timer"].python_source
    assert '"titleFontSize": 20' in by_id["statistic-component-token"].python_source
    assert '"contentFontSize": 20' in by_id["statistic-component-token"].python_source
    assert 'styles={"function": "statistic.semanticStyles"}' in by_id["statistic-style-class"].python_source


def test_statistic_function_examples_only_show_referenced_functions():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = set(re.findall(r"dacfuncs\.([A-Za-z_$][\w$]*\.[A-Za-z_$][\w$]*)\s*=", demo.javascript_source))
        assert definitions == references, demo.id


def test_statistic_fragments_resolve_slots_functions_and_preserve_timer_deadline():
    statistic_source = STATISTIC_FRAGMENT.read_text(encoding="utf-8")
    timer_source = TIMER_FRAGMENT.read_text(encoding="utf-8")

    assert "resolveAntdProps(" in statistic_source
    assert "renderDashSlot(title)" in statistic_source
    assert "renderDashSlot(prefix)" in statistic_source
    assert "renderDashSlot(suffix)" in statistic_source
    assert "renderDashSlot(value)" in statistic_source
    assert "hasValueNode" in statistic_source
    assert "() => renderedValue" in statistic_source
    assert "requestAnimationFrame(animate)" not in statistic_source
    assert '"formatter"' in (ROOT / "src" / "utils" / "antd.tsx").read_text(encoding="utf-8")
    assert "setProps?.({ value" not in timer_source
    assert "onChange=" not in timer_source
    assert "n_changes" not in timer_source
    assert "n_finishes: (n_finishes || 0) + 1" in timer_source


def test_statistic_value_accepts_a_dash_component():
    value = dac.CountUp(end=112893)
    statistic = dac.Statistic(value=value)

    assert statistic.value is value


def test_statistic_dash_state_updates_the_controlled_value_with_discrete_callbacks():
    demo = next(item for item in DEMOS if item.id == "statistic-dash-state")

    assert demo.source == "dash"
    assert 'Output("statistic-state", "value")' in demo.python_callback
    assert 'Output("statistic-state-output", "children")' in demo.python_callback
    assert 'Input("statistic-state-increase", "n_clicks")' in demo.python_callback
    assert "value = 112893 + (n_clicks or 0) * 1000" in demo.python_callback
    assert "n_changes" not in demo.python_callback
    assert "n_finishes" not in demo.python_callback
    statistic = demo.layout().children[0]
    assert statistic.__class__.__name__ == "Statistic"
    assert statistic.value == 112893
    assert statistic.precision == 2


def test_statistic_dash_state_synchronizes_the_displayed_value(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/statistic")
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.find_element("id", "statistic-state-output"))
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            len(
                driver.find_elements(
                    "css selector",
                    '[data-usage-demo-id="statistic-animated"] .ant-statistic-content-value > span',
                )
            )
            == 2
        )
    )
    assert (
        len(
            dash_duo.driver.find_elements(
                "css selector",
                '[data-usage-demo-id="statistic-formatter"] .ant-statistic-content-value > span',
            )
        )
        == 1
    )
    assert dash_duo.find_element("#statistic-state-output").text == "value=112893"
    assert dash_duo.find_element('[data-usage-demo-id="statistic-dash-state"] .ant-statistic-content-value').text == "112,893.00"

    dash_duo.driver.execute_script("document.getElementById('statistic-state-increase').click()")
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.find_element("#statistic-state-output").text == "value=113893")
    assert dash_duo.find_element('[data-usage-demo-id="statistic-dash-state"] .ant-statistic-content-value').text == "113,893.00"
    assert dash_duo.get_logs() == []
