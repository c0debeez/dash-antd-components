from pathlib import Path

from dash import Dash, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs.app import create_app
from docs.examples.data_display.calendar import CALENDAR_JS, DEMOS, NOTICE_CALENDAR_OPTIONS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_calendar_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "calendar-basic",
        "calendar-notice",
        "calendar-select",
        "calendar-card",
        "calendar-custom-header",
        "calendar-week",
        "calendar-event-range",
        "calendar-lunar",
        "calendar-lunar-state",
        "calendar-valid-range",
        "calendar-style-class",
        "calendar-dash-state",
    ]


def test_calendar_examples_only_use_supported_dash_props():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    limited = by_id["calendar-valid-range"].layout()
    notice = by_id["calendar-notice"].layout()
    assert isinstance(limited, dac.Calendar)
    assert limited.validRange == ["2026-07-05", "2026-08-25"]
    assert limited.disabledDate == {"function": "calendar.disableWeekends"}
    assert notice.cellRender == {
        "function": "calendar.noticeCell",
        "options": NOTICE_CALENDAR_OPTIONS,
    }


def test_calendar_function_references_cover_official_render_hooks():
    assert "dacfuncs.calendar.noticeCell =" in CALENDAR_JS
    assert "dacfuncs.calendar.customHeader =" in CALENDAR_JS
    assert "dacfuncs.calendar.eventRange =" in CALENDAR_JS
    assert "dacfuncs.calendar.disableWeekends =" in CALENDAR_JS
    assert "dacfuncs.calendar.semanticStyles =" in CALENDAR_JS
    assert "var dac = window.dash_antd_components" in CALENDAR_JS
    assert "React.createElement(dac.Badge" in CALENDAR_JS
    assert '"ul"' in CALENDAR_JS
    assert "var(--ant-padding-xs) + var(--ant-margin-xs) / 2" in CALENDAR_JS
    assert 'height: "calc(var(--ant-control-height-sm) - var(--ant-margin-xxs))"' in CALENDAR_JS


def test_calendar_notice_renderer_matches_antd_cell_render_contract():
    notice_source = CALENDAR_JS.split("dacfuncs.calendar.customHeader", 1)[0]

    assert 'if (info.type === "month")' in notice_source
    assert "React.createElement(dac.Badge" in notice_source
    assert '"ul"' in notice_source
    assert 'React.createElement("section"' in notice_source
    assert "if (!items.length) return info.originNode" not in notice_source
    assert "var notices =" not in notice_source
    assert "options.notices" in notice_source
    assert "options.monthData" in notice_source


def test_calendar_lunar_example_uses_lazy_lunar_calendar_extension():
    lunar = next(demo for demo in DEMOS if demo.id == "calendar-lunar").layout()

    assert isinstance(lunar, dac.LunarCalendar)


def test_calendar_function_examples_only_show_their_referenced_javascript():
    function_demos = [demo for demo in DEMOS if FUNCTION_REFERENCE.search(demo.python_source)]

    assert function_demos
    for demo in function_demos:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert shown == references, demo.id


def test_calendar_dash_state_distinguishes_change_panel_and_select_events():
    state_demo = next(demo for demo in DEMOS if demo.id == "calendar-dash-state")
    callback = state_demo.python_callback

    assert 'Input("calendar-state", "value")' in callback
    assert 'Input("calendar-state", "mode")' in callback
    assert 'Input("calendar-state", "selectSource")' in callback
    assert 'Input("calendar-state", "n_changes")' in callback
    assert 'Input("calendar-state", "n_panel_changes")' in callback
    assert 'Input("calendar-state", "n_selects")' in callback
    assert state_demo.source == "dash"


def test_calendar_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-display/calendar.md").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.calendar.block-1 -->" in markdown
    assert "<!-- i18n:document.calendar.block-2 -->" in markdown
    assert "<!-- api:Calendar -->" in markdown
    assert "<!-- api:LunarCalendar -->" in markdown


def test_calendar_fragment_normalizes_dayjs_values_and_reports_events():
    source = (ROOT / "src/components/fragments/Calendar.tsx").read_text(encoding="utf-8")

    assert 'typeof defaultValue === "string" ? dayjs(defaultValue)' in source
    assert "validRange[0]" in source
    assert "validRange[1]" in source
    assert "defaultValue={calendarDefaultValue}" in source
    assert "n_changes: (n_changes || 0) + 1" in source
    assert "n_panel_changes: (n_panel_changes || 0) + 1" in source
    assert "selectSource: info.source" in source
    assert "n_selects: (n_selects || 0) + 1" in source
    assert "const antdProps = cleanAntdProps" in source
    assert "props: antdProps" in source
    assert "renderDashSlot(renderer(current, info))" in source
    assert "renderDashSlot(resolvedHeaderRender(...args))" in source
    assert "renderDashSlotAtPath" not in source


def test_dash_slot_renderer_keeps_react_key_off_dash_component_props():
    source = (ROOT / "src/utils/dash3.ts").read_text(encoding="utf-8")

    assert "key: index ?? undefined" not in source
    assert "key: index ?? 0" not in source
    assert source.count("createElement(React.Fragment, { key: index }, rendered)") == 2
    assert "props[key] = renderDashComponent(props[key]);" in source
    assert "newRenderDashComponent(newProps[key], null" in source


def test_calendar_event_range_bars_are_continuous_across_date_cells(dash_duo):
    event_demo = next(demo for demo in DEMOS if demo.id == "calendar-event-range")
    app = Dash(__name__, assets_folder=str(ROOT / "assets"))
    app.layout = html.Div(event_demo.layout())

    dash_duo.start_server(app)
    dash_duo.wait_for_element('[title="发布窗口"]', timeout=30)
    bars = dash_duo.driver.find_elements(By.CSS_SELECTOR, '[title="发布窗口"]')

    assert len(bars) == 3
    bounds = [bar.rect for bar in bars]
    assert abs(bounds[0]["x"] + bounds[0]["width"] - bounds[1]["x"]) <= 1
    assert abs(bounds[1]["x"] + bounds[1]["width"] - bounds[2]["x"]) <= 1
    assert dash_duo.get_logs() == []


def test_calendar_notice_cells_do_not_duplicate_date_numbers(dash_duo):
    notice_demo = next(demo for demo in DEMOS if demo.id == "calendar-notice")
    app = Dash(__name__, assets_folder=str(ROOT / "assets"))
    app.layout = html.Div(notice_demo.layout())

    dash_duo.start_server(app)
    event_cell = dash_duo.wait_for_element('[title="2026-07-08"]', timeout=30)
    ordinary_cell = dash_duo.wait_for_element('[title="2026-07-09"]', timeout=30)

    assert len(event_cell.find_elements(By.CSS_SELECTOR, ".ant-picker-calendar-date-value")) == 1
    assert len(ordinary_cell.find_elements(By.CSS_SELECTOR, ".ant-picker-calendar-date-value")) == 1
    assert len(event_cell.find_elements(By.CSS_SELECTOR, ".ant-badge-status")) == 2

    dash_duo.find_element(".ant-radio-button-wrapper:nth-child(2)").click()
    backlog = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_elements(By.XPATH, "//*[normalize-space()='Backlog number']")
    )[0]
    assert "1394" in backlog.find_element(By.XPATH, "..").text
    assert dash_duo.get_logs() == []


def test_calendar_document_page_does_not_emit_console_errors(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/calendar")
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-picker-calendar")) >= 14
    )

    assert dash_duo.get_logs() == []
