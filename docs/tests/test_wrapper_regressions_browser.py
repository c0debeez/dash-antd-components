import json

import pytest
from dash import Dash, Input, Output, State, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_form_fields_update_controls_without_replacing_them(dash_duo):
    app = Dash(__name__)
    initial = {"account": {"name": "Before"}, "enabled": False}
    app.layout = html.Div(
        [
            html.Button("Fill", id="fill"),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(id="account-name", value="Before"),
                        name=["account", "name"],
                        label="Name",
                        rules=[{"required": True}],
                    ),
                    dac.FormItem(dac.Switch(id="enabled"), name="enabled", valuePropName="checked"),
                    dac.Button("Submit", id="submit", htmlType="submit"),
                ],
                id="form",
                scrollToFirstError={"focus": True},
                initialValues=initial,
                fields=[{"name": ["account", "name"], "value": "Before"}, {"name": ["enabled"], "value": False}],
            ),
            html.Pre(id="result"),
        ]
    )

    @app.callback(Output("form", "fields"), Input("fill", "n_clicks"), prevent_initial_call=True)
    def fill(clicks):
        return [{"name": ["account", "name"], "value": "After" if clicks == 1 else ""}, {"name": ["enabled"], "value": True}]

    @app.callback(Output("result", "children"), Input("form", "n_submit"), State("form", "values"), prevent_initial_call=True)
    def submission(_, values):
        return json.dumps(values)

    dash_duo.start_server(app)
    field = dash_duo.wait_for_element("#account-name")
    assert dash_duo.find_element("label[for=account-name]")
    wait = WebDriverWait(dash_duo.driver, 8)
    dash_duo.find_element("#fill").click()
    wait.until(lambda _: field.get_property("value") == "After")
    assert dash_duo.find_element("#enabled").get_attribute("aria-checked") == "true"
    dash_duo.find_element("#enabled").click()
    dash_duo.find_element("#submit").click()
    dash_duo.wait_for_contains_text("#result", '"enabled": false')
    assert json.loads(dash_duo.find_element("#result").text) == {"account": {"name": "After"}, "enabled": False}
    dash_duo.find_element("#fill").click()
    wait.until(lambda _: field.get_property("value") == "")
    assert field == dash_duo.find_element("#account-name")
    dash_duo.find_element("#submit").click()
    wait.until(lambda driver: driver.switch_to.active_element == field)
    assert not dash_duo.get_logs()


def test_silent_validation_does_not_publish_an_outdated_failure(dash_duo, tmp_path):
    (tmp_path / "validators.js").write_text(
        """
        const pending = window.pendingValidators = [];
        const funcs = window.dashAntdFunctions = window.dashAntdFunctions || {};
        funcs.waitForTest = () => new Promise((resolve, reject) => {
            pending.push(error => error ? reject(new Error(error)) : resolve());
        });
        """
    )
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = html.Div(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(id="value"),
                        name="value",
                        rules=[{"validator": {"function": "waitForTest"}}],
                    ),
                    dac.Button("Submit", id="submit", htmlType="submit"),
                ],
                id="form",
                initialValues={"value": "ready"},
                validateOnly=True,
                validateTrigger=[],
                valid=False,
            ),
            html.Pre(id="validity"),
            html.Pre(id="submission"),
        ]
    )
    app.clientside_callback(
        "valid => { (window.validityHistory ||= []).push(valid); return String(valid); }",
        Output("validity", "children"),
        Input("form", "valid"),
    )
    app.clientside_callback("String", Output("submission", "children"), Input("form", "n_submit"))

    dash_duo.start_server(app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 8)

    def validate(index, error=None):
        wait.until(lambda driver: driver.execute_script("return window.pendingValidators?.length > arguments[0]", index))
        driver.execute_script("window.pendingValidators[arguments[0]](arguments[1])", index, error)

    field = dash_duo.wait_for_element("#value")
    validate(0)
    dash_duo.wait_for_text_to_equal("#validity", "true")
    driver.execute_script("window.validityHistory = []")
    field.send_keys("x")
    wait.until(lambda driver: driver.execute_script("return window.pendingValidators.length === 2"))
    dash_duo.find_element("#submit").click()
    wait.until(lambda driver: driver.execute_script("return window.pendingValidators.length === 3"))
    validate(1)
    driver.execute_async_script("requestAnimationFrame(() => requestAnimationFrame(arguments[0]))")
    validate(2)
    dash_duo.wait_for_text_to_equal("#submission", "1")
    assert driver.execute_script("return !window.validityHistory.includes(false)")

    dash_duo.find_element("#submit").click()
    wait.until(lambda driver: driver.execute_script("return window.pendingValidators.length === 4"))
    field.send_keys("y")
    driver.execute_async_script("requestAnimationFrame(() => requestAnimationFrame(arguments[0]))")
    assert driver.execute_script("return window.pendingValidators.length") == 4
    validate(3)
    validate(4, "The new value is invalid")
    dash_duo.wait_for_text_to_equal("#validity", "false")
    assert dash_duo.find_element("#submission").text == "1"
    assert not driver.find_elements(By.CSS_SELECTOR, ".ant-form-item-explain-error")
    assert not dash_duo.get_logs()


def test_tabs_reports_repeated_edits_without_resetting_the_action(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Tabs(id="tabs", type="editable-card", items=[{"key": "first", "label": "First", "children": "Content"}]),
            html.Pre(id="edits"),
        ]
    )
    app.clientside_callback(
        "(count, action, key) => [count, action, key ?? '-'].join(':')",
        Output("edits", "children"),
        Input("tabs", "n_edit"),
        State("tabs", "editAction"),
        State("tabs", "editedKey"),
    )
    dash_duo.start_server(app)
    for expected in ("1:add:-", "2:add:-"):
        dash_duo.wait_for_element(".ant-tabs-nav-add").click()
        dash_duo.wait_for_text_to_equal("#edits", expected)
    dash_duo.wait_for_element(".ant-tabs-tab-remove").click()
    dash_duo.wait_for_text_to_equal("#edits", "3:remove:first")
    assert not dash_duo.get_logs()


@pytest.mark.parametrize("component", [dac.Tree, dac.DirectoryTree])
def test_tree_load_false_does_not_emit_load_events(dash_duo, component):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Section(
                component(id=tree_id, loadData=enabled, treeData=[{"key": tree_id, "title": tree_id, "isLeaf": False}]),
                id=f"host-{tree_id}",
            )
            for tree_id, enabled in (("disabled-load", False), ("enabled-load", True))
        ]
        + [html.Pre("unchanged", id="disabled-result"), html.Pre(id="enabled-result")]
    )
    for tree_id, output in (("disabled-load", "disabled-result"), ("enabled-load", "enabled-result")):
        app.clientside_callback(
            "node => node.key", Output(output, "children"), Input(tree_id, "loadedNode"), prevent_initial_call=True
        )

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#host-disabled-load .ant-tree-switcher").click()
    dash_duo.wait_for_element("#host-disabled-load .ant-tree-switcher_open")
    dash_duo.wait_for_element("#host-enabled-load .ant-tree-switcher").click()
    dash_duo.wait_for_text_to_equal("#enabled-result", "enabled-load")
    assert dash_duo.find_element("#disabled-result").text == "unchanged"
    assert not dash_duo.get_logs()


@pytest.mark.parametrize("close", [True, False])
def test_popconfirm_loading_does_not_control_close(dash_duo, close):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Popconfirm(
                dac.Button("Open", id="open"),
                id="confirm",
                title="Confirm",
                trigger=["click"],
                closeOnConfirm=close,
                okButtonProps={"id": "confirm-ok", "loading": False},
            ),
            html.Pre(id="result"),
        ]
    )
    app.clientside_callback("String", Output("result", "children"), Input("confirm", "n_confirm"))
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#open").click()
    dash_duo.wait_for_element("#confirm-ok").click()
    dash_duo.wait_for_text_to_equal("#result", "1")
    if close:
        WebDriverWait(dash_duo.driver, 6).until(EC.invisibility_of_element_located((By.ID, "confirm-ok")))
    else:
        assert dash_duo.find_element("#confirm-ok").is_displayed()
    assert not dash_duo.get_logs()
