from dash import Dash

import dash_antd_components as dac


def test_login_controls_load_one_shared_async_group(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Form(
        [
            dac.FormItem(dac.Input(id="username"), name="username"),
            dac.FormItem(dac.PasswordInput(id="password"), name="password"),
            dac.FormItem(dac.Checkbox(id="remember"), name="remember", valuePropName="checked"),
        ],
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#username")
    dash_duo.wait_for_element("#password")
    dash_duo.wait_for_element("#remember")
    requests = dash_duo.driver.execute_script("""
        return performance.getEntriesByType('resource').map(item => new URL(item.name).pathname);
    """)
    assert sum(path.endswith("/async-form-controls.js") for path in requests) == 1
    assert not any(path.endswith(("/async-data-entry.js", "/async-form-upload.js")) for path in requests)
    assert dash_duo.get_logs() == []
