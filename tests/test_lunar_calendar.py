import json
from pathlib import Path

from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By

import dash_antd_components as dac
from docs.catalog import PAGES, PAGES_BY_KEY
from docs.examples.data_display.calendar import DEMOS, register_callbacks
from docs.i18n import LUNAR_CALENDAR_API_DESCRIPTIONS

ROOT = Path(__file__).resolve().parents[1]


def test_lunar_calendar_is_documented_on_calendar_page_only():
    page = PAGES_BY_KEY["calendar"]

    assert page.components == ("Calendar", "LunarCalendar")
    assert all(item.key != "lunar-calendar" for item in PAGES)
    assert {"calendar-lunar", "calendar-lunar-state"} <= {demo.id for demo in DEMOS}
    assert "<!-- api:LunarCalendar -->" in (ROOT / "docs" / "data-display" / "calendar.md").read_text(encoding="utf-8")


def test_lunar_calendar_dash_state_callback_is_registered():
    app = Dash(__name__)
    register_callbacks(app)

    callback = app.callback_map["calendar-lunar-state-output.children"]
    assert {(item["id"], item["property"]) for item in callback["inputs"]} == {
        ("calendar-lunar-state", "value"),
        ("calendar-lunar-state", "mode"),
        ("calendar-lunar-state", "selectSource"),
        ("calendar-lunar-state", "n_changes"),
        ("calendar-lunar-state", "n_panel_changes"),
        ("calendar-lunar-state", "n_selects"),
    }


def test_lunar_calendar_api_translations_cover_generated_props():
    generated = json.loads((ROOT / "docs" / "_generated" / "api.json").read_text(encoding="utf-8"))["components"]["LunarCalendar"]
    translated = LUNAR_CALENDAR_API_DESCRIPTIONS

    assert generated["page"] == "calendar"
    assert set(translated) == {prop["property"] for prop in generated["props"]}
    assert all(chinese and english for chinese, english in translated.values())


def test_lunar_calendar_component_exposes_dash_state_and_persistence():
    calendar = dac.LunarCalendar(
        id="lunar-calendar",
        value="2026-10-01",
        mode="month",
        persistence=True,
    )

    assert calendar.value == "2026-10-01"
    assert calendar.mode == "month"
    assert calendar.persistence is True
    assert any(
        "lunar-calendar" in resource.get("relative_package_path", "") for resource in dac.__dict__["LunarCalendar"]._js_dist
    )


def test_lunar_calendar_renders_holidays_and_updates_dash_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.LunarCalendar(id="lunar-calendar-browser", value="2026-10-01"),
            html.Div(id="lunar-calendar-browser-output"),
        ]
    )

    @app.callback(
        Output("lunar-calendar-browser-output", "children"),
        Input("lunar-calendar-browser", "value"),
        Input("lunar-calendar-browser", "mode"),
    )
    def show_state(value, mode):
        return f"{value}|{mode or 'month'}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#lunar-calendar-browser-output", "2026-10-01|month", timeout=30)
    holiday_cell = dash_duo.wait_for_element('[title="2026-10-01"]', timeout=30)

    assert "国庆节" in holiday_cell.text
    assert holiday_cell.find_element(By.CSS_SELECTOR, ".dac-lunar-calendar-lunar").text == "国庆节"
    assert dash_duo.driver.find_elements(By.CSS_SELECTOR, ".dac-lunar-calendar-weekend")

    dash_duo.find_element(".ant-radio-button-wrapper:nth-child(2)").click()
    dash_duo.wait_for_text_to_equal("#lunar-calendar-browser-output", "2026-10-01|year", timeout=10)
    month_cells = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".dac-lunar-calendar-month-cell")
    assert month_cells[9].text.startswith("10月（")
    assert dash_duo.get_logs() == []


def test_lunar_calendar_supports_component_and_config_provider_locales(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.LunarCalendar(
                id="lunar-calendar-default-locale",
                value="2026-10-01",
            ),
            dac.LunarCalendar(
                id="lunar-calendar-component-locale",
                value="2026-10-01",
                locale="en_US",
            ),
            dac.ConfigProvider(
                dac.LunarCalendar(
                    id="lunar-calendar-provider-locale",
                    value="2026-10-01",
                ),
                locale="en_US",
            ),
        ]
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element(".dac-lunar-calendar", timeout=30)
    default_calendar, component_locale, provider_locale = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".dac-lunar-calendar")

    assert "国庆节" in default_calendar.text
    assert "National Day" in component_locale.text
    assert "National Day" in provider_locale.text
    assert "Month" in component_locale.text
    assert "Year" in provider_locale.text
    assert dash_duo.get_logs() == []
