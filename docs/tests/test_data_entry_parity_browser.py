from __future__ import annotations

import base64

import pytest
from dash import Dash, dcc, html
from flask import jsonify, request
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry import cascader, date_picker, form, input, mentions, select, upload
from src.layouts.registry import DEMOS

PNG = (
    "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAAAKUlEQVR4nO3NQQkAAAgEsOtkWtNq"
    "Ch/CYP9luk5FIBAIBAKBQCAQfAkWiKAsamplpJAAAAAASUVORK5CYII="
)


def start_demo_app(dash_duo, tmp_path, ids, register=None):
    demos = [DEMOS[id_] for id_ in ids]
    assets = [f"(function () {{\n{demo.javascript_source}\n}})();" for demo in demos if demo.javascript_source]
    (tmp_path / "functions.js").write_text("\n".join(assets))
    app = Dash(__name__, assets_folder=str(tmp_path), suppress_callback_exceptions=True)
    app.layout = html.Div(
        [dcc.Store(id="locale", data="en-us"), html.Button("Outside", id="outside")]
        + [html.Section(demo.layout(), id=f"demo-{demo.id}") for demo in demos]
    )
    if register:
        register(app)
    dash_duo.start_server(app)
    return WebDriverWait(dash_duo.driver, 8)


def test_select_adds_options_and_discards_stale_search(dash_duo, tmp_path):
    wait = start_demo_app(dash_duo, tmp_path, ("select-users", "select-custom-popup"), select.register_callbacks)
    search = dash_duo.wait_for_element("#select-users-search")
    search.send_keys("a")
    dash_duo.wait_for_element("#demo-select-users .ant-select-loading")
    # Let the short query leave debounce so its slower response races the new one.
    dash_duo.driver.execute_async_script("setTimeout(arguments[0], 400)")
    search.send_keys("l")
    dash_duo.wait_for_contains_text(".ant-select-dropdown:not(.ant-select-dropdown-hidden)", "Alice Chen")
    dash_duo.driver.execute_async_script("setTimeout(arguments[0], 1100)")
    popup = dash_duo.find_element(".ant-select-dropdown:not(.ant-select-dropdown-hidden)")
    assert "Bella Wang" not in popup.text
    assert "Alicia Perez" in popup.text
    dash_duo.find_element("#outside").click()

    dash_duo.find_element("#demo-select-custom-popup .ant-select").click()
    editor = dash_duo.wait_for_element('input[placeholder="输入新选项"]')
    editor.send_keys("  Bananas  ", Keys.ENTER)
    dash_duo.wait_for_contains_text(".ant-select-dropdown:not(.ant-select-dropdown-hidden)", "Bananas")
    editor.send_keys("Bananas")
    wait.until(lambda driver: not driver.find_element(By.XPATH, "//button[normalize-space(.)='新增选项']").is_enabled())
    dash_duo.find_element("#outside").click()
    dash_duo.find_element("#demo-select-custom-popup .ant-select").click()
    dash_duo.wait_for_contains_text(".ant-select-dropdown:not(.ant-select-dropdown-hidden)", "Bananas")
    assert not dash_duo.get_logs()


def test_cascader_toggle_and_mentions_search(dash_duo, tmp_path):
    def register(app):
        cascader.register_callbacks(app)
        mentions.register_callbacks(app)

    wait = start_demo_app(dash_duo, tmp_path, ("cascader-panel", "mentions-async"), register)
    toggle = dash_duo.wait_for_element("#cascader-panel-disabled")
    menu = (By.CSS_SELECTOR, "#demo-cascader-panel .ant-cascader-menu")
    wait.until(lambda driver: driver.find_elements(*menu))
    dash_duo.wait_for_element(".cascader-parity-empty .ant-empty")
    toggle.click()
    wait.until(lambda driver: driver.find_elements(By.CSS_SELECTOR, "#demo-cascader-panel .ant-cascader-menu-item-disabled"))
    assert toggle.get_attribute("aria-checked") == "true"
    toggle.click()
    wait.until(lambda _: toggle.get_attribute("aria-checked") == "false")

    dash_duo.wait_for_element("#mentions-async-control").send_keys("@ant")
    dash_duo.wait_for_contains_text(".ant-mentions-dropdown", "ant-design")
    assert not dash_duo.get_logs()


def test_form_silent_validation(dash_duo, tmp_path):
    wait = start_demo_app(dash_duo, tmp_path, ("form-validate-only",), form.register_silent_validation)
    submit = dash_duo.wait_for_element("#form-validate-only-submit")
    assert not submit.is_enabled()
    fields = dash_duo.find_elements("#form-validate-only-form input")
    fields[0].send_keys("Alice")
    age = fields[1]
    age.send_keys("0")
    assert not submit.is_enabled()
    assert not dash_duo.find_elements("#form-validate-only-form .ant-form-item-explain-error")
    age.send_keys(Keys.CONTROL, "a", Keys.NULL, "21")
    wait.until(lambda _: submit.is_enabled())
    submit.click()
    dash_duo.wait_for_contains_text("#form-validate-only-result", "Alice")
    dash_duo.find_element("#form-validate-only-form button[type=reset]").click()
    wait.until(lambda _: not submit.is_enabled())
    assert not dash_duo.get_logs()


def test_form_parent_fields_and_manual_validation(dash_duo, tmp_path):
    def register(app):
        form.register_parent_fields(app)
        form.register_prime_validation(app)

    wait = start_demo_app(dash_duo, tmp_path, ("form-parent-fields", "form-manual-validation"), register)
    field = dash_duo.wait_for_element("#form-parent-fields-form input")
    assert field.get_attribute("value") == "bob"
    field.send_keys(Keys.END, "c")
    dash_duo.wait_for_contains_text("#form-parent-fields-result", "bobc")
    dash_duo.find_element("#form-parent-fields-fill").click()
    wait.until(
        lambda driver: driver.execute_script("return document.querySelector('#form-parent-fields-form input')?.value") == "alice"
    )
    prime = dash_duo.find_element("#form-prime-number")
    prime.send_keys(Keys.ARROW_UP)
    dash_duo.wait_for_contains_text("#demo-form-manual-validation .ant-form-item-explain", "8 到 12 之间的质数是 11。")
    assert not dash_duo.get_logs()


def test_date_external_and_numeric_input(dash_duo, tmp_path):
    def register(app):
        date_picker.register_external_panel(app, "single")
        date_picker.register_external_panel(app, "range")
        input.register_numeric_tooltip(app)

    wait = start_demo_app(dash_duo, tmp_path, ("date-picker-external-panel", "input-tooltip"), register)
    dash_duo.wait_for_element("#date-external-single-label").click()
    dash_duo.wait_for_element('.ant-dropdown-menu [data-menu-id$="-custom"]').click()
    dash_duo.wait_for_element(".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-cell-in-view").click()
    wait.until(lambda driver: not driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden)"))

    numeric = dash_duo.find_element("#input-numeric-tooltip")
    numeric.send_keys("001234.50")
    dash_duo.wait_for_contains_text(".ant-tooltip:not(.ant-tooltip-hidden)", "1,234.50")
    numeric.send_keys("x")
    wait.until(lambda _: numeric.get_attribute("value") == "001234.50")
    dash_duo.find_element("#outside").click()
    wait.until(lambda _: numeric.get_attribute("value") == "1234.50")
    assert not dash_duo.get_logs()


def test_date_custom_panel_and_buddhist_display(dash_duo, tmp_path):
    wait = start_demo_app(dash_duo, tmp_path, ("date-picker-custom-panel", "date-picker-buddhist-era"))
    field = dash_duo.wait_for_element("#demo-date-picker-custom-panel input")
    field.click()
    slider = dash_duo.wait_for_element('.ant-picker-dropdown [role="slider"]')
    slider.send_keys(Keys.ARROW_RIGHT)
    dash_duo.wait_for_contains_text(".ant-picker-dropdown output", "2026-07-31")
    dash_duo.find_element(".ant-picker-dropdown button.ant-btn-primary").click()
    wait.until(lambda _: field.get_attribute("value") == "2026-07-31")
    dates = dash_duo.find_elements("#demo-date-picker-buddhist-era input")
    assert [item.get_attribute("value") for item in dates] == ["2567-01-01", "2567-01-01 13:30:00"]
    assert not dash_duo.get_logs()


def test_transfer_moves_rows_and_tree_nodes(dash_duo, tmp_path):
    wait = start_demo_app(dash_duo, tmp_path, ("transfer-table", "transfer-tree"))
    table = "#demo-transfer-table"
    dash_duo.wait_for_element(f'{table} tr[data-row-key="5"] input').click()
    dash_duo.find_element(f"{table} .ant-transfer-actions button:first-child").click()
    wait.until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, f'{table} .ant-transfer-section:last-child tr[data-row-key="5"]')
    )
    tree = "#demo-transfer-tree"
    dash_duo.wait_for_element(f"{tree} .ant-tree-treenode:not(.ant-tree-treenode-disabled) .ant-tree-checkbox").click()
    dash_duo.find_element(f"{tree} .ant-transfer-actions button:first-child").click()
    dash_duo.wait_for_contains_text(f"{tree} .ant-transfer-section:last-child", "节点 0")
    assert not dash_duo.get_logs()


@pytest.mark.parametrize("demo_id", ["upload-manual", "upload-transform", "upload-oss", "upload-crop-list"])
def test_upload_posts_real_bytes(dash_duo, tmp_path, demo_id):
    requests = []

    def register(app):
        @app.server.post("/api/upload")
        def receive_upload():
            file = request.files["file"]
            requests.append((file.filename, file.read(), dict(request.form)))
            return jsonify(success=True)

        if demo_id == "upload-manual":
            upload.register_manual_upload(app)
        elif demo_id == "upload-crop-list":
            upload.register_image_preview(app, "upload-crop-list-control")

    wait = start_demo_app(dash_duo, tmp_path, (demo_id,), register)
    image = tmp_path / "sample.png"
    source = base64.b64decode(PNG)
    image.write_bytes(source)
    dash_duo.wait_for_element(f"#demo-{demo_id} input[type=file]").send_keys(str(image))
    if demo_id == "upload-manual":
        dash_duo.wait_for_contains_text("#demo-upload-manual", "sample.png")
        assert not requests
        dash_duo.find_element("#upload-manual-send").click()
    elif demo_id == "upload-crop-list":
        dash_duo.wait_for_element(".ant-modal .ant-btn-primary").click()
    wait.until(lambda _: requests)
    dash_duo.wait_for_element(f"#demo-{demo_id} .ant-upload-list-item-done")
    name, data, fields = requests[0]
    if demo_id == "upload-transform":
        assert name == "sample-watermarked.png" and data != source and data.startswith(b"\x89PNG")
    elif demo_id == "upload-crop-list":
        assert name == "sample.png" and data.startswith(b"\x89PNG")
        dash_duo.find_element("#demo-upload-crop-list .ant-upload-list-item-actions a").click()
        dash_duo.wait_for_element('#upload-crop-list-control-image[src^="data:image/"]')
    else:
        assert name == "sample.png" and data == source
    if demo_id == "upload-oss":
        assert fields == {"key": "demo/sample.png", "policy": "DEMO_POLICY", "signature": "DEMO_SIGNATURE"}
    assert not dash_duo.get_logs()
