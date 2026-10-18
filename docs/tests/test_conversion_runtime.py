import json

from dash import Dash
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_table_updates_without_stale_data_and_keeps_editing_on_theme_change(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Table(
            id="conversion-table",
            columns=[
                {"title": "Value", "dataIndex": "value", "render": {"function": "conversion.render"}},
                {"title": "Editable", "dataIndex": "name", "editable": {"saveOnBlur": True}},
            ],
            dataSource=[{"key": str(index), "value": "before", "name": f"Row {index}"} for index in range(1000)],
        ),
        id="conversion-provider",
        locale="en_US",
        theme={"algorithm": "default"},
    )
    app.index_string = app.index_string.replace(
        "{%renderer%}",
        """<script>
window.conversionRenders = [];
window.dashAntdFunctions = {conversion: {render: (value, record, index, options, context) => {
    if (index === 0) window.conversionRenders.push([value, context.props.dataSource[0].value]);
    return value;
}}};
</script>{%renderer%}""",
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#conversion-table tbody tr:first-child td:first-child", "before")
    dash_duo.driver.execute_script("""
window.conversionRenders = [];
window.dash_clientside.set_props('conversion-table', {
    dataSource: Array.from({length: 1000}, (_, i) => ({key: String(i), value: 'after', name: `Row ${i}`}))
});
""")
    dash_duo.wait_for_text_to_equal("#conversion-table tbody tr:first-child td:first-child", "after")
    renders = dash_duo.driver.execute_script("return window.conversionRenders")
    assert renders and all(value == context_value == "after" for value, context_value in renders), renders

    button = dash_duo.driver.find_element(By.CSS_SELECTOR, "#conversion-table tbody tr:first-child td:nth-child(2) button")
    button.click()
    control = dash_duo.wait_for_element("#conversion-table tbody input")
    control.send_keys(Keys.CONTROL, "a")
    control.send_keys(Keys.BACKSPACE)
    control.send_keys("Draft retained")
    dash_duo.driver.execute_script("""
window.dash_clientside.set_props('conversion-provider', {theme: {algorithm: 'dark'}, locale: 'zh_CN'});
""")
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: (
            driver.find_element(By.CSS_SELECTOR, "#conversion-table tbody input").get_attribute("value") == "Draft retained"
        )
    )
    control = dash_duo.driver.find_element(By.CSS_SELECTOR, "#conversion-table tbody input")
    control.send_keys(Keys.ENTER)
    dash_duo.wait_for_text_to_equal("#conversion-table tbody tr:first-child td:nth-child(2) button", "Draft retained")
    assert dash_duo.get_logs() == []


def test_fragment_resize_publishes_only_breakpoints_and_locale_load_is_scoped(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [dac.Fragment(id="conversion-fragment", tokenKeys=["colorPrimary"]), dac.Pagination(total=100)],
        id="conversion-provider",
        locale="en_US",
    )
    app.index_string = app.index_string.replace(
        "{%renderer%}",
        """<script>
window.fragmentPatches = [];
const OriginalFragment = window.dash_antd_components.Fragment;
window.dash_antd_components = {...window.dash_antd_components, Fragment: function(props) {
    return React.createElement(OriginalFragment, {...props, setProps: function(patch) {
        window.fragmentPatches.push(patch);
        props.setProps(patch);
    }});
}};
</script>{%renderer%}""",
    )
    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 15).until(
        lambda driver: driver.execute_script("return window.fragmentPatches.some(p => p.token)")
    )
    dash_duo.driver.set_window_size(1200, 900)
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.execute_script("return window.fragmentPatches.some(p => p.screens?.lg === true)")
    )
    dash_duo.driver.execute_script("window.fragmentPatches = []")
    dash_duo.driver.set_window_size(500, 900)
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.execute_script("return window.fragmentPatches.some(p => p.screens?.lg === false)")
    )
    patches = dash_duo.driver.execute_script("return window.fragmentPatches")
    assert all(set(patch) <= {"screens", "activeBreakpoints"} for patch in patches), json.dumps(patches)
    dash_duo.driver.execute_script("window.dash_clientside.set_props('conversion-provider', {locale: 'fr_FR'})")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script("return window.fragmentPatches.some(p => p.locale === 'fr')")
    )
    chunks = dash_duo.driver.execute_script("""
return performance.getEntriesByType('resource').map(entry => entry.name).filter(name => name.includes('async-locale'));
""")
    assert chunks and all("async-locale-fr.js" in chunk for chunk in chunks), chunks
    assert dash_duo.get_logs() == []
