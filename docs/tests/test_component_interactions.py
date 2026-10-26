import json
import os
import socket
import time
import uuid
from pathlib import Path
from typing import Any, TypedDict, cast

from dash import Dash, Input, Output, Patch, State, ctx, dcc, html, set_props
from flask import Response
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry.upload import register_callbacks as register_upload_callbacks
from src.callbacks.extensions.sheet import population_analysis_update
from src.layouts.data_entry.upload.layout import sortable_file_list
from src.layouts.extensions.infographic.layout import SWOT_SYNTAX
from src.layouts.extensions.sheet.layout import mini_chart as sheet_mini_chart
from src.layouts.extensions.sheet.layout import population_analysis as sheet_population_analysis
from src.layouts.general.float_button.layout import basic as float_button_basic

import dash_antd_components as dac
from dash_antd_components.Sheet import SheetDataConfigType

from .component_cases import ASSETS_FOLDER, IMAGE_DATA_URI


class ExportLabels(TypedDict):
    copyOriginalText: str
    copyFormatText: str
    downloadOriginalText: str
    downloadFormatText: str


def assert_no_browser_errors(dash_duo, ignored_network_hosts=()):
    time.sleep(0.2)
    logs = dash_duo.get_logs()
    if ignored_network_hosts:
        logs = [
            entry
            for entry in logs
            if not (entry.get("source") == "network" and any(host in entry.get("message", "") for host in ignored_network_hosts))
        ]
    assert logs == []


def test_tree_default_keys_do_not_become_controlled(dash_duo):
    nodes = [{"key": "root", "title": "Root", "children": [{"key": "child", "title": "Child"}]}]
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Tree(
                id="tree-default-keys",
                treeData=nodes,
                checkable=True,
                defaultExpandedKeys=["root"],
                defaultCheckedKeys=["child"],
                defaultSelectedKeys=["child"],
            ),
            dac.Tree(
                id="tree-controlled-keys",
                treeData=nodes,
                checkable=True,
                expandedKeys=["root"],
                checkedKeys=["child"],
                selectedKeys=["child"],
            ),
        ]
    )

    dash_duo.start_server(app)
    for tree_id in ("tree-default-keys", "tree-controlled-keys"):
        selector = f"#{tree_id}"
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, selector=selector: len(driver.find_elements(By.CSS_SELECTOR, f"{selector} .ant-tree-title")) == 2
        )
        assert len(dash_duo.find_elements(f"{selector} .ant-tree-checkbox-checked")) == 1
        assert len(dash_duo.find_elements(f"{selector} .ant-tree-node-selected")) == 1
    assert_no_browser_errors(dash_duo)


def test_upload_sortable_list_removes_each_file_on_first_click(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src" / "assets"),
    )
    files = [{"uid": f"file-{index}", "name": f"File {index}.txt", "status": "done"} for index in range(3)]
    app.layout = dac.DragDropProvider(
        dac.Upload(
            id="tested-sortable-upload",
            fileList=files,
            itemRender={"function": "upload.sortableItem"},
        ),
    )

    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        port = port_socket.getsockname()[1]
    dash_duo.start_server(app, port=port)
    remove_selector = ".ant-upload-list-item-action"
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, remove_selector)) == 3)

    for expected_count in (2, 1):
        dash_duo.driver.find_elements(By.CSS_SELECTOR, remove_selector)[0].click()
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, count=expected_count: len(driver.find_elements(By.CSS_SELECTOR, remove_selector)) == count
        )

    assert_no_browser_errors(dash_duo)


def test_upload_sortable_list_removes_only_selected_file_after_reorder(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src" / "assets"),
        suppress_callback_exceptions=True,
    )
    app.layout = html.Div([sortable_file_list(), html.Pre(id="upload-sort-order")])
    register_upload_callbacks(app)
    app.clientside_callback(
        "files => files.map(file => file.uid).join(',')",
        Output("upload-sort-order", "children"),
        Input("upload-sortable-target", "fileList"),
    )
    dash_duo.start_server(app)

    source = dash_duo.wait_for_element('[data-dnd-sortable="-1"]', timeout=30)
    target = dash_duo.find_element('[data-dnd-sortable="-3"]')
    ActionChains(dash_duo.driver).move_to_element_with_offset(source, 12, 10).click_and_hold().move_by_offset(0, 4).pause(
        0.1
    ).move_to_element(target).pause(0.2).release().perform()

    def file_order(driver):
        return driver.execute_script(
            "return [...document.querySelectorAll('.ant-upload-list-item-container')]"
            ".map(item => [...item.querySelectorAll('[data-dnd-sortable]')]"
            ".map(sortable => sortable.getAttribute('data-dnd-sortable')))"
        )

    dash_duo.wait_for_text_to_equal("#upload-sort-order", "-2,-3,-1,-4,-5")
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: file_order(driver) == [["-2"], ["-3"], ["-1"], ["-4"], ["-5"]])
    for removed_id, remaining in [
        ("-1", [["-2"], ["-3"], ["-4"], ["-5"]]),
        ("-3", [["-2"], ["-4"], ["-5"]]),
    ]:
        container = dash_duo.driver.find_element(
            By.CSS_SELECTOR,
            f'.ant-upload-list-item-container:has([data-dnd-sortable="{removed_id}"])',
        )
        container.find_element(By.CSS_SELECTOR, ".ant-upload-list-item-action").click()
        dash_duo.wait_for_text_to_equal("#upload-sort-order", ",".join(group[0] for group in remaining))
        WebDriverWait(dash_duo.driver, 10).until(lambda driver, expected=remaining: file_order(driver) == expected)

    assert_no_browser_errors(dash_duo)


def test_upload_download_starts_browser_download_and_updates_dash_state(dash_duo, tmp_path):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Upload(
                dac.Button("Upload"),
                id="tested-upload-download",
                action="/tested-upload-download",
                showUploadList={"showDownloadIcon": True, "showRemoveIcon": False},
            ),
            html.Div(id="tested-upload-download-state"),
        ]
    )

    @app.server.post("/tested-upload-download")
    def accept_upload():
        return {"success": True}

    @app.callback(
        Output("tested-upload-download-state", "children"),
        Input("tested-upload-download", "downloadFile"),
        prevent_initial_call=True,
    )
    def show_downloaded_file(file):
        return (file or {}).get("name", "")

    upload_path = tmp_path / "download-me.txt"
    upload_path.write_text("download content", encoding="utf-8")

    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        port = port_socket.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.driver.execute_script(
        """
        window.__testedUploadDownload = null;
        const originalCreateObjectURL = URL.createObjectURL.bind(URL);
        URL.createObjectURL = function (blob) {
            window.__testedUploadDownload = {type: blob.type, size: blob.size};
            return originalCreateObjectURL(blob);
        };
        """
    )
    upload_input = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, "input#tested-upload-download[type=file]")
    )
    upload_input.send_keys(str(upload_path))
    download_icon = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, ".anticon-download")
    )
    assert isinstance(download_icon, WebElement)
    download_icon.find_element(By.XPATH, "ancestor::button").click()

    dash_duo.wait_for_text_to_equal("#tested-upload-download-state", "download-me.txt", timeout=10)
    downloaded = dash_duo.driver.execute_script("return window.__testedUploadDownload")
    assert downloaded["size"] == len("download content")
    assert_no_browser_errors(dash_duo)


def test_tree_select_line_demo_shows_node_icons(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Switch(id="tested-tree-select-show-icon", checked=False),
            dac.TreeSelect(
                id="tested-tree-select-line",
                treeData=[
                    {
                        "value": "parent",
                        "title": "parent",
                        "icon": "carry-out-outlined",
                        "children": [
                            {
                                "value": "leaf",
                                "title": "leaf",
                                "icon": "carry-out-outlined",
                            }
                        ],
                    }
                ],
                treeDefaultExpandAll=True,
                treeIcon=False,
                treeLine={"showLeafIcon": False},
                style={"width": 300},
            ),
        ]
    )

    @app.callback(
        Output("tested-tree-select-line", "treeIcon"),
        Input("tested-tree-select-show-icon", "checked"),
    )
    def update_tree_icon(show_icon):
        return show_icon

    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        port = port_socket.getsockname()[1]
    dash_duo.driver.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled": True})
    dash_duo.start_server(app, port=port)
    selector = WebDriverWait(dash_duo.driver, 10).until(lambda driver: driver.find_element(By.ID, "tested-tree-select-line"))
    assert isinstance(selector, WebElement)
    selector.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree [role=treeitem]")) == 2
    )
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-iconEle .anticon-carry-out")

    dash_duo.find_element("#tested-tree-select-show-icon").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-iconEle .anticon-carry-out")) == 2
    )
    assert_no_browser_errors(dash_duo)


def test_tree_select_load_data_waits_for_dash_tree_update(dash_duo):
    initial_tree_data = [
        {
            "id": 1,
            "pId": 0,
            "value": "1",
            "title": "Expand to load",
            "isLeaf": False,
        }
    ]
    app = Dash(__name__)
    app.layout = dac.TreeSelect(
        id="tested-tree-select-async",
        treeDataSimpleMode=True,
        treeData=initial_tree_data,
        loadData=True,
        style={"width": 300},
    )

    @app.callback(
        Output("tested-tree-select-async", "treeData"),
        Input("tested-tree-select-async", "loadedNode"),
        State("tested-tree-select-async", "treeData"),
        prevent_initial_call=True,
    )
    def append_tree_nodes(node, tree_data):
        time.sleep(0.5)
        parent_id = node.get("id", node.get("value"))
        return [
            *tree_data,
            {"id": "child-1", "pId": parent_id, "value": "child-1", "title": "Child 1", "isLeaf": False},
            {"id": "child-2", "pId": parent_id, "value": "child-2", "title": "Child 2", "isLeaf": True},
            {"id": "child-3", "pId": parent_id, "value": "child-3", "title": "Child 3", "isLeaf": True},
        ]

    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        port = port_socket.getsockname()[1]
    dash_duo.driver.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled": True})
    dash_duo.start_server(app, port=port)
    dash_duo.find_element("#tested-tree-select-async").click()
    switcher = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, ".ant-select-tree [role=treeitem] .ant-select-tree-switcher")
    )
    assert isinstance(switcher, WebElement)
    switcher.click()
    WebDriverWait(dash_duo.driver, 3).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-switcher .anticon-loading")
    )
    time.sleep(0.2)
    assert dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-switcher .anticon-loading")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree [role=treeitem]")) == 4
    )
    assert "Child 1" in dash_duo.driver.find_element(By.CSS_SELECTOR, ".ant-select-tree").text
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-switcher .anticon-loading")
    assert_no_browser_errors(dash_duo)


def test_chart_data_patch_keeps_continuous_update_animation(dash_duo):
    def data(start):
        return [{"time": index, "value": 20 + index % 4} for index in range(start, start + 8)]

    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Update", id="tested-chart-update"),
            dac.Chart(
                id="tested-g2",
                options={
                    "type": "line",
                    "data": data(0),
                    "encode": {
                        "x": "time",
                        "y": "value",
                        "key": "tested-series",
                        "updateDuration": 1000,
                        "updateEasing": "linear",
                    },
                },
                style={"height": 300},
            ),
            html.Div(id="tested-chart-status"),
        ]
    )

    @app.callback(
        Output("tested-g2", "options"),
        Output("tested-chart-status", "children"),
        Input("tested-chart-update", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_g2(_):
        options = Patch()
        options["data"] = data(1)
        return options, "updated"

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-g2 canvas", timeout=30)
    dash_duo.find_element("#tested-chart-update").click()
    dash_duo.wait_for_text_to_equal("#tested-chart-status", "updated", timeout=30)

    time.sleep(0.45)
    middle_frame = dash_duo.driver.execute_script("return arguments[0].toDataURL();", canvas)
    time.sleep(0.3)
    late_frame = dash_duo.driver.execute_script("return arguments[0].toDataURL();", canvas)

    assert middle_frame != late_frame
    assert_no_browser_errors(dash_duo)


def test_chart_builtin_button_exports_image_in_browser(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Chart(
        id="tested-chart-export",
        options={
            "type": "interval",
            "data": [{"category": "A", "value": 12}],
            "encode": {"x": "category", "y": "value"},
        },
        export={"format": "png", "filename": "tested-chart-chart", "pixelRatio": 2},
        style={"height": 300},
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#tested-chart-export canvas", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.__testedG2Export = null;
        const originalClick = HTMLAnchorElement.prototype.click;
        HTMLAnchorElement.prototype.click = function () {
            if (this.download === 'tested-chart-chart.png' && this.href.startsWith('data:image/png')) {
                window.__testedG2Export = {type: 'image/png', size: atob(this.href.split(',')[1]).length};
            }
            return originalClick.call(this);
        };
        """
    )

    dash_duo.find_element("#tested-chart-export .dac-image-export-button").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.execute_script("return window.__testedG2Export") is not None)
    exported = dash_duo.driver.execute_script("return window.__testedG2Export")

    assert exported["type"] == "image/png"
    assert exported["size"] > 0
    assert_no_browser_errors(dash_duo)


def test_chart_auto_loads_ava_chunk_and_renders(dash_duo):
    app = Dash(__name__)
    data = [
        {"genre": "Sports", "sold": 275},
        {"genre": "Strategy", "sold": 115},
        {"genre": "Action", "sold": 120},
        {"genre": "Shooter", "sold": 350},
        {"genre": "Other", "sold": 150},
    ]
    app.layout = html.Div(
        [
            dac.Button("Auto", id="tested-chart-auto-trigger"),
            dac.Chart(
                id="tested-chart-auto",
                options={
                    "type": "interval",
                    "data": data,
                    "encode": {"x": "genre", "y": "sold"},
                },
                style={"height": 300},
            ),
            html.Div(id="tested-chart-auto-status"),
        ]
    )

    @app.callback(
        Output("tested-chart-auto", "options"),
        Output("tested-chart-auto-status", "children"),
        Input("tested-chart-auto-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def enable_auto(_):
        return {"type": "auto", "data": data}, "auto"

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-chart-auto canvas", timeout=30)
    initial_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert not any("async-chart-ava.js" in resource for resource in initial_resources)

    dash_duo.find_element("#tested-chart-auto-trigger").click()
    dash_duo.wait_for_text_to_equal("#tested-chart-auto-status", "auto", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: any(
            "async-chart-ava.js" in resource
            for resource in driver.execute_script("return performance.getEntriesByType('resource').map((entry) => entry.name);")
        )
    )
    canvas = dash_duo.wait_for_element("#tested-chart-auto canvas", timeout=30)
    dimensions = dash_duo.driver.execute_script(
        "return {width: arguments[0].width, height: arguments[0].height};",
        canvas,
    )
    assert dimensions["width"] > 0
    assert dimensions["height"] > 0
    assert_no_browser_errors(dash_duo)


def test_chart_sunburst_plot_extension_renders(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Chart(
        id="tested-chart-sunburst",
        options={
            "type": "sunburst",
            "data": {
                "value": {
                    "name": "root",
                    "children": [
                        {
                            "name": "Products",
                            "children": [
                                {"name": "Hardware", "value": 38},
                                {"name": "Software", "value": 62},
                            ],
                        },
                        {
                            "name": "Services",
                            "children": [
                                {"name": "Consulting", "value": 25},
                                {"name": "Support", "value": 35},
                            ],
                        },
                    ],
                }
            },
            "encode": {"value": "value", "color": "name"},
            "interaction": {"drillDown": {"isFixedColor": True}},
        },
        style={"height": 300},
    )

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-chart-sunburst canvas", timeout=30)
    dimensions = dash_duo.driver.execute_script(
        "return {width: arguments[0].width, height: arguments[0].height};",
        canvas,
    )
    has_rendered_pixels = WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            """
            const canvas = arguments[0];
            const pixels = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
            for (let index = 3; index < pixels.length; index += 4) {
                if (pixels[index] !== 0) return true;
            }
            return false;
            """,
            canvas,
        )
    )

    assert dimensions["width"] > 0
    assert dimensions["height"] > 0
    assert has_rendered_pixels
    assert_no_browser_errors(dash_duo)


def test_infographic_async_render_and_editable_config(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Update", id="tested-infographic-update"),
            dac.Infographic(
                id="tested-infographic",
                options="""
infographic list-row-simple-horizontal-arrow
data
  lists
    - label One
      desc First step
    - label Two
      desc Second step
""".strip(),
                config={"editable": True},
                style={"height": 300},
            ),
            dac.Infographic(
                id="tested-infographic-json",
                options={
                    "template": "list-row-simple-horizontal-arrow",
                    "data": {
                        "lists": [
                            {"label": "JSON One", "desc": "First step"},
                            {"label": "JSON Two", "desc": "Second step"},
                        ]
                    },
                },
                config={"padding": 16},
                style={"height": 300},
            ),
            dac.Infographic(
                id="tested-infographic-swot",
                options=SWOT_SYNTAX,
                style={"height": 560},
            ),
            dac.ConfigProvider(
                dac.Infographic(
                    id="tested-infographic-dark",
                    options="""
infographic list-row-simple-horizontal-arrow
data
  lists
    - label Dark Label
      desc Dark description
""".strip(),
                    style={"height": 240},
                ),
                theme={"algorithm": "dark"},
            ),
        ]
    )

    @app.callback(
        Output("tested-infographic", "options"),
        Input("tested-infographic-update", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_infographic(_):
        return """
infographic list-row-simple-horizontal-arrow
data
  lists
    - label Updated
      desc Updated from Dash
""".strip()

    dash_duo.start_server(app)
    svg = dash_duo.wait_for_element("#tested-infographic svg", timeout=30)
    assert "One" in svg.text
    json_svg = dash_duo.wait_for_element("#tested-infographic-json svg", timeout=30)
    assert "JSON One" in json_svg.text
    swot_svg = dash_duo.wait_for_element("#tested-infographic-swot svg", timeout=30)
    swot_text = set(swot_svg.text.splitlines())
    assert {"S", "W", "O", "T", "SWOT分析"} <= swot_text
    swot_content = swot_svg.text.replace("\n", "")
    assert "领先的技术研发能力" in swot_content
    assert "宏观经济不确定性" in swot_content
    dash_duo.wait_for_element("#tested-infographic-dark svg", timeout=30)
    dark_text_fills = dash_duo.driver.execute_script(
        """
        return Array.from(document.querySelectorAll('#tested-infographic-dark svg text')).map((node) => ({
            text: node.textContent,
            fill: getComputedStyle(node).fill,
        }));
        """
    )
    visible_dark_text = [item for item in dark_text_fills if item["text"].strip()]
    assert visible_dark_text
    assert all(item["fill"] == "rgb(255, 255, 255)" for item in visible_dark_text), visible_dark_text
    dash_duo.find_element("#tested-infographic-update").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: "Updated" in dash_duo.find_element("#tested-infographic svg").text)

    resources = dash_duo.driver.execute_script("return performance.getEntriesByType('resource').map((entry) => entry.name);")
    assert any("async-infographic.js" in resource for resource in resources)
    assert_no_browser_errors(dash_duo)


def test_infographic_builtin_buttons_export_png_and_svg(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Infographic(
                id="tested-infographic-export-png",
                options="""
infographic list-row-simple-horizontal-arrow
data
  lists
    - label Export
      desc Image export
""".strip(),
                export={"format": "png", "filename": "tested-infographic", "pixelRatio": 1},
                style={"height": 240},
            ),
            dac.Infographic(
                id="tested-infographic-export-svg",
                options="""
infographic list-row-simple-horizontal-arrow
data
  lists
    - label Export
      desc SVG export
""".strip(),
                export={"format": "svg", "filename": "tested-infographic"},
                style={"height": 240},
            ),
        ]
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#tested-infographic-export-png svg", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.__testedInfographicDownloads = [];
        HTMLAnchorElement.prototype.click = function () {
            window.__testedInfographicDownloads.push(this.download);
        };
        """
    )

    dash_duo.find_element("#tested-infographic-export-png .dac-image-export-button").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: "tested-infographic.png" in driver.execute_script("return window.__testedInfographicDownloads")
    )
    dash_duo.find_element("#tested-infographic-export-svg .dac-image-export-button").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: "tested-infographic.svg" in driver.execute_script("return window.__testedInfographicDownloads")
    )
    assert_no_browser_errors(dash_duo)


def test_infographic_swot_tracks_config_provider_theme(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Dark", id="tested-infographic-swot-theme"),
            dac.ConfigProvider(
                dac.Infographic(
                    id="tested-infographic-swot-themed",
                    options=SWOT_SYNTAX,
                    style={"height": 560},
                ),
                id="tested-infographic-swot-provider",
                theme={"algorithm": "default"},
            ),
        ]
    )

    @app.callback(
        Output("tested-infographic-swot-provider", "theme"),
        Input("tested-infographic-swot-theme", "n_clicks"),
        prevent_initial_call=True,
    )
    def use_dark_theme(_):
        return {"algorithm": "dark"}

    dash_duo.start_server(app)
    svg = dash_duo.wait_for_element("#tested-infographic-swot-themed svg", timeout=30)
    assert "SWOT分析" in svg.text
    initial_svg = svg.get_attribute("outerHTML")
    initial_text_fills = dash_duo.driver.execute_script(
        """
        return Array.from(document.querySelectorAll('#tested-infographic-swot-themed svg *'))
            .filter((node) => node.children.length === 0 && node.textContent.trim())
            .map((node) => {
                const style = getComputedStyle(node);
                return [style.color, style.fill, style.backgroundColor];
            });
        """
    )

    dash_duo.find_element("#tested-infographic-swot-theme").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _driver: dash_duo.find_element("#tested-infographic-swot-themed svg").get_attribute("outerHTML") != initial_svg
    )
    themed_svg = dash_duo.find_element("#tested-infographic-swot-themed svg")
    themed_text_fills = dash_duo.driver.execute_script(
        """
        return Array.from(document.querySelectorAll('#tested-infographic-swot-themed svg *'))
            .filter((node) => node.children.length === 0 && node.textContent.trim())
            .map((node) => {
                const style = getComputedStyle(node);
                return [style.color, style.fill, style.backgroundColor];
            });
        """
    )
    assert "SWOT分析" in themed_svg.text
    assert initial_text_fills
    assert themed_text_fills
    assert themed_text_fills != initial_text_fills
    assert_no_browser_errors(dash_duo)


def test_sheet_grid_analysis_tooltip_drills_down_and_resets(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src" / "assets"))
    app.layout = dac.ConfigProvider(sheet_population_analysis())

    @app.callback(
        Output("sheet-population-sheet", "dataCfg"),
        Output("sheet-population-sheet", "options"),
        Output("sheet-population-sheet", "sheetType"),
        Output("sheet-population-title", "children"),
        Output("sheet-population-context", "children"),
        Output("sheet-population-reset", "disabled"),
        Output("sheet-population-sheet", "key"),
        Output("sheet-population-state", "data"),
        Input("sheet-population-mode", "value"),
        Input("sheet-population-sheet", "eventData"),
        Input("sheet-population-reset", "n_clicks"),
        State("sheet-population-state", "data"),
    )
    def update_population(mode, event_data, _reset, state):
        return population_analysis_update(mode, event_data, state, "zh-cn", ctx.triggered_id)

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#sheet-population-sheet canvas", timeout=40)

    position = WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            const cell = sheet && sheet.facet.getDataCells()[0];
            if (!cell) return null;
            const meta = cell.getMeta();
            return {x: meta.x + meta.width / 2, y: meta.y + meta.height / 2};
            """
        )
    )
    ActionChains(dash_duo.driver).move_to_element_with_offset(canvas, position["x"], position["y"]).perform()
    drill_button = WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: next(
            (
                button
                for button in driver.find_elements(By.CSS_SELECTOR, ".antv-sheet-tooltip-container button")
                if button.is_displayed() and button.text == "下钻"
            ),
            False,
        )
    )
    assert isinstance(drill_button, WebElement)
    assert "月初信用卡支出" in dash_duo.find_element(".antv-sheet-tooltip-container").text
    drill_button.click()

    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            return sheet && sheet.dataCfg.fields.rows[0] === 'type';
            """
        )
    )
    reset = dash_duo.find_element("#sheet-population-reset")
    assert reset.is_enabled()
    reset.click()
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            return sheet && sheet.dataCfg.fields.rows[0] === 'level';
            """
        )
    )

    canvas = dash_duo.wait_for_element("#sheet-population-sheet canvas", timeout=20)
    positions = WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            const cells = sheet && sheet.facet.getDataCells().slice(0, 2);
            if (!cells || cells.length < 2) return null;
            return cells.map((cell) => {
                const meta = cell.getMeta();
                return {x: meta.x + meta.width / 2, y: meta.y + meta.height / 2};
            });
            """
        )
    )
    (
        ActionChains(dash_duo.driver)
        .move_to_element_with_offset(canvas, positions[0]["x"], positions[0]["y"])
        .click()
        .key_down(Keys.SHIFT)
        .move_to_element_with_offset(canvas, positions[1]["x"], positions[1]["y"])
        .click()
        .key_up(Keys.SHIFT)
        .move_to_element_with_offset(canvas, positions[0]["x"], positions[0]["y"])
        .perform()
    )
    merge_button = WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: next(
            (
                button
                for button in driver.find_elements(By.CSS_SELECTOR, ".antv-sheet-tooltip-container button")
                if button.is_displayed() and button.text == "合并"
            ),
            False,
        )
    )
    assert isinstance(merge_button, WebElement)
    merge_button.click()
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            return Boolean(sheet && sheet.options.mergedCellsInfo?.length);
            """
        )
    )
    reset = dash_duo.find_element("#sheet-population-reset")
    assert reset.is_enabled()
    reset.click()
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#sheet-population-sheet canvas').__s2_instance__;
            return Boolean(
                sheet &&
                sheet.dataCfg.fields.rows[0] === 'level' &&
                !sheet.options.mergedCellsInfo?.length
            );
            """
        )
    )

    for mode_label, value_field_count in (("单人群占比表", 1), ("多人群对比表", 3)):
        next(
            label for label in dash_duo.find_elements("#sheet-population-mode .ant-radio-wrapper") if label.text == mode_label
        ).click()
        tooltip_expectation = WebDriverWait(dash_duo.driver, 20).until(
            lambda driver, expected_count=value_field_count: driver.execute_script(
                """
                const sheet = document.querySelector('#sheet-population-sheet canvas')?.__s2_instance__;
                if (sheet?.dataCfg.fields.values.length !== arguments[0]) return null;
                const cell = sheet?.facet.getDataCells()[0];
                if (!cell) return null;
                const meta = cell.getMeta();
                const fields = sheet.dataCfg.fields;
                const values = (query, names) => names.map((name) => query?.[name]).filter(Boolean);
                const title = [
                    values(meta.colQuery, fields.columns).join('/'),
                    values(meta.rowQuery, fields.rows).join('/'),
                ].filter(Boolean).join('，');
                const valueField = meta.valueField || meta.field;
                const metric = sheet.dataCfg.meta.find((item) => item.field === valueField)?.name || valueField;
                return {
                    x: meta.x + meta.width / 2,
                    y: meta.y + meta.height / 2,
                    title,
                    metric,
                    value: cell.getActualText(),
                };
                """,
                expected_count,
            )
        )
        canvas = dash_duo.wait_for_element("#sheet-population-sheet canvas", timeout=20)
        ActionChains(dash_duo.driver).move_to_element_with_offset(
            canvas,
            tooltip_expectation["x"],
            tooltip_expectation["y"],
        ).perform()
        tooltip_text = WebDriverWait(dash_duo.driver, 20).until(
            lambda driver, expected_title=tooltip_expectation["title"]: next(
                (
                    tooltip.text
                    for tooltip in driver.find_elements(By.CSS_SELECTOR, ".antv-sheet-tooltip-container")
                    if tooltip.is_displayed() and expected_title in tooltip.text
                ),
                False,
            )
        )
        assert isinstance(tooltip_text, str)
        assert tooltip_expectation["metric"] in tooltip_text
        assert str(tooltip_expectation["value"]) in tooltip_text

    assert_no_browser_errors(dash_duo)


def test_sheet_async_render_update_event_and_dark_theme(dash_duo):
    def data_cfg(value=100) -> SheetDataConfigType:
        return {
            "fields": {"rows": ["region"], "columns": ["category"], "values": ["sales"]},
            "data": [{"region": "East", "category": "Office", "sales": value}],
        }

    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Update", id="tested-sheet-update"),
            dac.Sheet(
                id="tested-s2",
                dataCfg=data_cfg(),
                events=["cell:click"],
                adaptive={"width": True, "height": False},
                style={"width": 640, "height": 320},
            ),
            dac.ConfigProvider(
                dac.Sheet(id="tested-sheet-dark", dataCfg=data_cfg(), style={"width": 640, "height": 260}),
                theme={"algorithm": "dark"},
            ),
            html.Div(id="tested-sheet-event"),
            html.Pre(id="tested-sheet-click-data"),
        ]
    )

    @app.callback(
        Output("tested-sheet-event", "children"),
        Input("tested-s2", "selectionState"),
    )
    def show_sheet_event(selected_data):
        return "selection" if selected_data else "none"

    @app.callback(Output("tested-sheet-click-data", "children"), Input("tested-s2", "eventData"))
    def show_sheet_click_data(event_data):
        return json.dumps(event_data) if event_data else ""

    @app.callback(
        Output("tested-s2", "dataCfg"),
        Output("tested-s2", "options"),
        Input("tested-sheet-update", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_s2(_):
        return data_cfg(200), {"showSeriesNumber": True}

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-s2 canvas", timeout=30)
    dash_duo.wait_for_element("#tested-sheet-dark canvas", timeout=30)
    assert dash_duo.find_element("#tested-sheet-dark").get_attribute("data-dac-sheet-theme") == "dark"
    dark_theme = dash_duo.driver.execute_script(
        """
        const sheet = document.querySelector('#tested-sheet-dark canvas').__s2_instance__;
        return {
            name: sheet.getThemeName(),
            background: sheet.theme.background.color,
            dataCellBackground: sheet.theme.dataCell.cell.backgroundColor,
        };
        """
    )
    assert dark_theme == {
        "name": "dark",
        "background": "#141414",
        "dataCellBackground": "#141414",
    }

    initial_height = dash_duo.driver.execute_script(
        "return document.querySelector('#tested-s2 canvas').__s2_instance__.options.height"
    )
    dash_duo.driver.execute_script("document.getElementById('tested-s2').style.width = '520px'")
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            driver.execute_script("return document.querySelector('#tested-s2 canvas').__s2_instance__.options.width") == 520
        )
    )
    assert (
        dash_duo.driver.execute_script("return document.querySelector('#tested-s2 canvas').__s2_instance__.options.height")
        == initial_height
    )

    ActionChains(dash_duo.driver).move_to_element_with_offset(canvas, 320, 160).click().perform()
    dash_duo.wait_for_text_to_equal("#tested-sheet-event", "selection", timeout=30)
    cell_position = dash_duo.driver.execute_script(
        """
        const sheet = document.querySelector('#tested-s2 canvas').__s2_instance__;
        const meta = sheet.facet.getDataCells()[0].getMeta();
        return {x: meta.x + meta.width / 2, y: meta.y + meta.height / 2};
        """
    )
    ActionChains(dash_duo.driver).move_to_element_with_offset(
        canvas,
        cell_position["x"],
        cell_position["y"],
    ).click().perform()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.find_element(By.ID, "tested-sheet-click-data").text)
    click_data = json.loads(dash_duo.find_element("#tested-sheet-click-data").text)
    assert click_data["schemaVersion"] == 1
    assert click_data["source"] == "s2"
    assert click_data["name"] == "cell:click"
    assert click_data["category"] == "pointer"
    assert "cellType" in click_data["detail"]["cell"]
    assert "meta" not in click_data["detail"]["cell"]
    assert "spreadsheet" not in click_data["detail"]["cell"]
    assert isinstance(click_data["sequence"], int)
    assert isinstance(click_data["timestamp"], int)

    ActionChains(dash_duo.driver).move_to_element_with_offset(
        canvas,
        cell_position["x"],
        cell_position["y"],
    ).click().perform()
    dash_duo.wait_for_text_to_equal("#tested-sheet-event", "none", timeout=30)

    dash_duo.find_element("#tested-sheet-update").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector('#tested-s2 canvas').__s2_instance__;
            return sheet.dataCfg.data[0].sales === 200 && sheet.options.showSeriesNumber === true;
            """
        )
    )
    resources = dash_duo.driver.execute_script("return performance.getEntriesByType('resource').map((entry) => entry.name);")
    assert any("async-sheet.js" in resource for resource in resources)
    assert_no_browser_errors(dash_duo)


def test_sheet_export_supports_custom_and_default_triggers(dash_duo):
    data_cfg: SheetDataConfigType = {
        "fields": {"rows": ["province"], "columns": ["category"], "values": ["sales"]},
        "data": [{"province": "Zhejiang", "category": "Office", "sales": 100}],
    }
    export_labels: ExportLabels = {
        "copyOriginalText": "Copy raw",
        "copyFormatText": "Copy formatted",
        "downloadOriginalText": "Download raw",
        "downloadFormatText": "Download formatted",
    }
    app = Dash(__name__)
    app.layout = dac.Sheet(
        dac.Space(
            [
                dac.SheetExport(dac.Button("Custom export", id="tested-sheet-custom-export"), **export_labels),
                dac.SheetExport(id="tested-sheet-default-export", fileName="sales", **export_labels),
            ],
            style={"marginBottom": 12},
        ),
        id="tested-sheet-export-sheet",
        dataCfg=data_cfg,
        options={"interaction": {"copy": {"enable": True}}},
        style={"height": 280},
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#tested-sheet-export-sheet canvas", timeout=30)
    dash_duo.find_element("#tested-sheet-custom-export").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: "Download formatted" in driver.find_element(By.CSS_SELECTOR, ".ant-dropdown-menu").text
    )
    menu_text = dash_duo.find_element(".ant-dropdown-menu").text
    assert all(label in menu_text for label in export_labels.values())

    ActionChains(dash_duo.driver).send_keys(Keys.ESCAPE).perform()
    dash_duo.driver.execute_script(
        """
        window.__testedS2Download = null;
        HTMLAnchorElement.prototype.click = function () {
            window.__testedS2Download = this.download;
        };
        """
    )
    dash_duo.find_element("#tested-sheet-default-export button").click()
    download_item = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item") if item.text == "Download raw"),
            None,
        )
    )
    assert isinstance(download_item, WebElement)
    download_item.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script("return window.__testedS2Download") == "sales.csv"
    )
    assert_no_browser_errors(dash_duo)


def test_sheet_switcher_submits_visible_fields_and_loading_overlay(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ConfigProvider(
                dac.SheetSwitcher(
                    id="tested-sheet-switcher",
                    rows={"items": [{"id": "province"}, {"id": "city"}]},
                    columns={"items": [{"id": "type"}]},
                    values={
                        "selectable": True,
                        "items": [{"id": "sales"}, {"id": "profit"}],
                    },
                ),
                theme={"algorithm": "dark"},
            ),
            html.Pre(id="tested-sheet-switcher-fields"),
            dac.Sheet(
                id="tested-sheet-loading",
                dataCfg={
                    "fields": {"rows": ["province"], "columns": ["type"], "values": ["sales"]},
                    "data": [{"province": "Zhejiang", "type": "Office", "sales": 100}],
                },
                loading=True,
                style={"height": 240},
            ),
        ]
    )

    @app.callback(Output("tested-sheet-switcher-fields", "children"), Input("tested-sheet-switcher", "fields"))
    def display_fields(fields):
        return json.dumps(fields, sort_keys=True) if fields else ""

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#tested-sheet-loading .ant-spin-spinning", timeout=30)
    dash_duo.find_element("#tested-sheet-switcher .antv-sheet-switcher-entry-button").click()
    overlay = dash_duo.wait_for_element(".dac-sheet-switcher-overlay", timeout=10)
    assert dash_duo.driver.execute_script(
        "return getComputedStyle(arguments[0]).getPropertyValue('--antv-sheet-container-background').trim()",
        overlay,
    )
    row_item = dash_duo.find_element(".antv-sheet-switcher-normal-list")
    original_left = row_item.rect["x"]
    ActionChains(dash_duo.driver).move_to_element(row_item).click_and_hold().move_by_offset(0, 24).perform()
    dragged_item = dash_duo.wait_for_element(".antv-sheet-switcher-content .antv-sheet-switcher-normal-list.dragging", timeout=10)
    assert abs(dragged_item.rect["x"] - original_left) < 10
    ActionChains(dash_duo.driver).release().perform()
    checkboxes = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, ".antv-sheet-switcher-content .ant-checkbox-input")
    )
    checkboxes[1].click()
    dash_duo.find_element(".antv-sheet-switcher-content .ant-btn-primary").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: json.loads(driver.find_element(By.ID, "tested-sheet-switcher-fields").text)["values"] == ["sales"]
    )
    assert_no_browser_errors(dash_duo)


def test_visualization_export_labels_follow_config_provider_locale(dash_duo):
    data_cfg: SheetDataConfigType = {
        "fields": {"rows": ["province"], "columns": ["category"], "values": ["sales"]},
        "data": [{"province": "Zhejiang", "category": "Office", "sales": 100}],
    }
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Chart(
                    id="tested-localized-g2-export",
                    options={
                        "type": "interval",
                        "data": [{"name": "A", "value": 1}],
                        "encode": {"x": "name", "y": "value"},
                    },
                    export=True,
                    style={"height": 240},
                ),
                dac.Chart(
                    id="tested-explicit-g2-export",
                    options={
                        "type": "interval",
                        "data": [{"name": "A", "value": 1}],
                        "encode": {"x": "name", "y": "value"},
                    },
                    export={"label": "Custom download label"},
                    style={"height": 240},
                ),
                dac.Sheet(
                    dac.SheetExport(id="tested-localized-sheet-export"),
                    id="tested-localized-sheet-sheet",
                    dataCfg=data_cfg,
                    style={"height": 280},
                ),
            ]
        ),
        locale="ja-jp",
    )

    dash_duo.start_server(app)
    localized_button = dash_duo.wait_for_element("#tested-localized-g2-export .dac-image-export-button", timeout=30)
    explicit_button = dash_duo.wait_for_element("#tested-explicit-g2-export .dac-image-export-button", timeout=30)
    assert localized_button.get_attribute("title") == "画像をダウンロード"
    assert explicit_button.get_attribute("title") == "Custom download label"

    dash_duo.wait_for_element("#tested-localized-sheet-sheet canvas", timeout=30)
    dash_duo.find_element("#tested-localized-sheet-export button").click()
    menu_text = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, ".ant-dropdown-menu").text
    )
    assert all(
        label in menu_text
        for label in (
            "元のデータをコピー",
            "書式付きデータをコピー",
            "元のデータをダウンロード",
            "書式付きデータをダウンロード",
        )
    )
    assert_no_browser_errors(dash_duo)


def test_sheet_mini_chart_colors_track_config_provider_theme(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Button("Dark", id="tested-sheet-mini-theme-button"),
            dac.ConfigProvider(
                sheet_mini_chart(),
                id="tested-sheet-mini-theme-provider",
                theme={"algorithm": "default"},
            ),
        ]
    )

    @app.callback(
        Output("tested-sheet-mini-theme-provider", "theme"),
        Input("tested-sheet-mini-theme-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def use_dark_theme(_):
        return {"algorithm": "dark"}

    dash_duo.start_server(app)
    dash_duo.wait_for_element("div#sheet-mini-chart[data-dac-sheet-theme] canvas", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            """
            const sheet = document.querySelector(
                'div#sheet-mini-chart[data-dac-sheet-theme] canvas'
            ).__s2_instance__;
            const layout = sheet && sheet.facet && sheet.facet.layoutResult;
            return layout && layout.colNodes.length >= 4 && layout.rowNodes.length >= 8
                && sheet.facet.getDataCells().length >= 20;
            """
        )
    )

    def mapped_text_color():
        return dash_duo.driver.execute_script(
            """
            const sheet = document.querySelector(
                'div#sheet-mini-chart[data-dac-sheet-theme] canvas'
            ).__s2_instance__;
            const mapping = sheet.options.conditions.text[0].mapping;
            return mapping(0, { colIndex: 0, meta: { fieldValue: 'measure-a' } }, null).fill;
            """
        )

    light_text_color = mapped_text_color()
    assert light_text_color

    dash_duo.find_element("#tested-sheet-mini-theme-button").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            driver.find_element(By.CSS_SELECTOR, "div#sheet-mini-chart[data-dac-sheet-theme]").get_attribute(
                "data-dac-sheet-theme"
            )
            == "dark"
        )
    )
    dash_duo.wait_for_element("div#sheet-mini-chart[data-dac-sheet-theme] canvas", timeout=30)
    dark_text_color = mapped_text_color()

    assert dark_text_color
    assert dark_text_color != light_text_color
    assert dark_text_color.lower() not in {"#000", "#000000", "black"}
    assert_no_browser_errors(dash_duo)


def test_chart_options_theme_supports_category_colors(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Chart(
        id="tested-chart-theme",
        options={
            "type": "interval",
            "theme": {"type": "classicDark", "view": {"viewFill": "#1f1f1f"}},
            "data": [
                {"category": "A", "value": 80},
                {"category": "B", "value": 60},
            ],
            "encode": {"x": "category", "y": "value", "color": "category"},
            "scale": {"y": {"domain": [0, 100]}},
        },
        style={"height": 300},
    )

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-chart-theme canvas", timeout=30)

    ActionChains(dash_duo.driver).move_to_element_with_offset(canvas, 200, 150).perform()
    tooltip = dash_duo.wait_for_element("#tested-chart-theme .g2-tooltip", timeout=10)
    tooltip_styles = dash_duo.driver.execute_script(
        """
        const tooltip = arguments[0];
        const style = getComputedStyle(tooltip);
        const readColor = (selector) => getComputedStyle(tooltip.querySelector(selector)).color;
        return {
            background: style.backgroundColor,
            color: style.color,
            title: readColor('.g2-tooltip-title'),
            name: readColor('.g2-tooltip-list-item-name-label'),
            value: readColor('.g2-tooltip-list-item-value'),
        };
        """,
        tooltip,
    )
    assert tooltip_styles == {
        "background": "rgb(31, 31, 31)",
        "color": "rgba(0, 0, 0, 0.65)",
        "title": "rgb(166, 166, 166)",
        "name": "rgb(166, 166, 166)",
        "value": "rgb(166, 166, 166)",
    }
    assert_no_browser_errors(dash_duo)


def test_chart_default_theme_follows_config_provider(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Chart(
            id="tested-chart-follow-theme",
            options={
                "type": "interval",
                "data": [
                    {"category": "A", "value": 80},
                    {"category": "B", "value": 60},
                ],
                "encode": {"x": "category", "y": "value", "color": "category"},
            },
            style={"height": 300},
        ),
        theme={"algorithm": "dark"},
    )

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("#tested-chart-follow-theme canvas", timeout=30)
    ActionChains(dash_duo.driver).move_to_element_with_offset(canvas, 200, 150).perform()
    tooltip = dash_duo.wait_for_element("#tested-chart-follow-theme .g2-tooltip", timeout=10)
    assert tooltip.value_of_css_property("background-color") == "rgba(31, 31, 31, 1)"
    assert_no_browser_errors(dash_duo)


def test_config_provider_switches_builtin_locale_and_dayjs_calendar_data(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.RadioGroup(
                id="tested-locale-control",
                options=[
                    {"label": "Français", "value": "fr_FR"},
                    {"label": "日本語", "value": "ja_JP"},
                ],
                value="fr_FR",
            ),
            dac.ConfigProvider(
                [
                    dac.DatePicker(id="tested-locale-placeholder"),
                    dac.DatePicker(id="tested-locale-calendar", value="2026-07-29"),
                ],
                id="tested-locale-provider",
                locale="fr_FR",
            ),
        ]
    )

    @app.callback(
        Output("tested-locale-provider", "locale"),
        Input("tested-locale-control", "value"),
    )
    def change_locale(locale):
        return locale

    dash_duo.start_server(app)
    placeholder = dash_duo.wait_for_element("#tested-locale-placeholder")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: placeholder.get_attribute("placeholder") == "Sélectionner une date")
    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert sum("async-locale.js" in resource for resource in loaded_resources) == 1
    assert not any("async-locale-" in resource for resource in loaded_resources)
    assert not any("antd-locale-" in resource or "dayjs-locale-" in resource for resource in loaded_resources)

    dash_duo.driver.execute_script("window.dash_clientside.set_props('tested-locale-control', {value: 'ja_JP'});")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: placeholder.get_attribute("placeholder") == "日付を選択")

    dash_duo.find_element("#tested-locale-calendar").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: "7月" in dash_duo.find_element(".ant-picker-header-view").text)
    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert sum("async-locale.js" in resource for resource in loaded_resources) == 1
    assert not any("async-locale-" in resource for resource in loaded_resources)
    assert_no_browser_errors(dash_duo)


def test_config_provider_accepts_json_serializable_custom_locale(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Empty(),
        locale={
            "locale": "cy",
            "Empty": {"description": "Dim data"},
        },
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text(".ant-empty-description", "Dim data")
    assert_no_browser_errors(dash_duo)


def test_global_on_error_displays_bounded_messages_through_fragment(dash_duo):
    max_count = 2

    def handle_error(error):
        set_props(
            "tested-error-messages",
            {
                "children": dac.Message(
                    content=str(error),
                    type="error",
                    duration=30,
                    config={"maxCount": max_count},
                    key=str(uuid.uuid4()),
                )
            },
        )

    app = Dash(__name__, on_error=handle_error)
    app.layout = dac.App(
        [
            dac.Button("Raise error", id="tested-error-trigger"),
            dac.Button("Show message", id="tested-regular-message-trigger"),
            html.Div("Ready", id="tested-error-output"),
            dac.Fragment(id="tested-regular-messages"),
            dac.Fragment(id="tested-error-messages"),
        ],
        component=False,
    )

    @app.callback(
        Output("tested-regular-messages", "children"),
        Input("tested-regular-message-trigger", "n_clicks"),
        State("tested-regular-messages", "children"),
        prevent_initial_call=True,
    )
    def show_regular_message(n_clicks, children):
        notices = children if isinstance(children, list) else ([] if children is None else [children])
        return [
            *notices,
            dac.Message(
                f"Regular message {n_clicks}",
                duration=30,
                key=str(uuid.uuid4()),
            ),
        ]

    @app.callback(
        Output("tested-error-output", "children"),
        Input("tested-error-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def raise_callback_error(n_clicks):
        raise RuntimeError(f"Callback failed {n_clicks}")

    dash_duo.start_server(app)
    trigger = dash_duo.wait_for_element("#tested-error-trigger")
    for click_count in range(1, 5):
        trigger.click()
        dash_duo.wait_for_contains_text(".ant-message", f"Callback failed {click_count}", timeout=10)

    assert dash_duo.find_element("#tested-error-output").text == "Ready"
    assert 1 <= len(dash_duo.find_elements(".ant-message-notice")) <= max_count

    regular_trigger = dash_duo.find_element("#tested-regular-message-trigger")
    for click_count in range(1, 5):
        dash_duo.driver.execute_script("arguments[0].click()", regular_trigger)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, click_count=click_count: any(
                f"Regular message {click_count}" in element.text
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-message")
            )
        )

    message_text = "\n".join(element.text for element in dash_duo.find_elements(".ant-message"))
    assert all(f"Regular message {click_count}" in message_text for click_count in range(1, 5))
    assert_no_browser_errors(dash_duo)


def test_layout_sider_reports_collapse_state_to_dash(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Layout(
        [
            dac.Sider(
                "Sider",
                id="tested-layout-sider",
                collapsible=True,
                collapsed=False,
            ),
            dac.Content(html.Div(id="tested-layout-sider-output")),
        ],
        hasSider=True,
    )

    @app.callback(
        Output("tested-layout-sider-output", "children"),
        Input("tested-layout-sider", "collapsed"),
        Input("tested-layout-sider", "collapseType"),
    )
    def show_collapse_state(collapsed, collapse_type):
        return f"{collapsed}:{collapse_type}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#tested-layout-sider-output", "False:None", timeout=30)
    dash_duo.find_element(".ant-layout-sider-trigger").click()
    dash_duo.wait_for_text_to_equal(
        "#tested-layout-sider-output",
        "True:clickTrigger",
        timeout=30,
    )

    assert "ant-layout-sider-collapsed" in dash_duo.find_element("#tested-layout-sider").get_attribute("class")
    assert_no_browser_errors(dash_duo)


def test_button_running_outputs_provide_auto_loading_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Button", id="auto-loading-button", type="primary"),
            html.Div(id="auto-loading-result"),
        ]
    )

    @app.callback(
        Output("auto-loading-result", "children"),
        Input("auto-loading-button", "n_clicks"),
        running=[
            (Output("auto-loading-button", "loading"), True, False),
            (Output("auto-loading-button", "children"), "Loading", "Button"),
        ],
        prevent_initial_call=True,
    )
    def run_task(n_clicks):
        time.sleep(0.4)
        return f"Completed {n_clicks}"

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#auto-loading-button", timeout=30)
    button.click()
    dash_duo.wait_for_text_to_equal("#auto-loading-button", "Loading")
    assert "ant-btn-loading" in button.get_attribute("class")

    dash_duo.wait_for_text_to_equal("#auto-loading-result", "Completed 1")
    dash_duo.wait_for_text_to_equal("#auto-loading-button", "Button")
    assert "ant-btn-loading" not in button.get_attribute("class")
    assert_no_browser_errors(dash_duo)


def test_typography_edit_and_ellipsis_events_publish_dash_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Paragraph(
                "This is editable.",
                id="typography-edit-state",
                editable=True,
                editing=False,
            ),
            html.Pre(id="typography-edit-output"),
            dac.Text(
                "Actions at the start",
                id="typography-actions-start",
                copyable=True,
                actions={"placement": "start"},
            ),
            dac.Paragraph("Copy through Dash", id="typography-copy-state", copyable=True),
            html.Pre(id="typography-copy-output"),
            dac.Switch(id="typography-ellipsis-toggle", checked=True),
            dac.Paragraph(
                "Ant Design typography " * 20,
                id="typography-ellipsis-state",
                ellipsis={"rows": 1, "expandable": "collapsible"},
                ellipsisExpanded=False,
                ellipsisVisible=False,
                style={"width": 240},
            ),
            html.Pre(id="typography-ellipsis-output"),
        ]
    )

    @app.callback(
        Output("typography-ellipsis-state", "ellipsis"),
        Input("typography-ellipsis-toggle", "checked"),
    )
    def toggle_ellipsis(enabled):
        return {"rows": 1, "expandable": "collapsible"} if enabled else False

    @app.callback(
        Output("typography-edit-output", "children"),
        Input("typography-edit-state", "editing"),
        Input("typography-edit-state", "editableText"),
        prevent_initial_call=True,
    )
    def show_edit_state(editing, editable_text):
        return json.dumps({"editing": editing, "editableText": editable_text}, sort_keys=True)

    @app.callback(
        Output("typography-copy-output", "children"),
        Input("typography-copy-state", "n_copy"),
        prevent_initial_call=True,
    )
    def show_copy_event(n_copy):
        return json.dumps({"type": "copy", "count": n_copy}, sort_keys=True)

    @app.callback(
        Output("typography-ellipsis-output", "children"),
        Input("typography-ellipsis-state", "ellipsisExpanded"),
        Input("typography-ellipsis-state", "ellipsisVisible"),
        prevent_initial_call=True,
    )
    def show_ellipsis_state(expanded, visible):
        return json.dumps({"ellipsisExpanded": expanded, "ellipsisVisible": visible}, sort_keys=True)

    dash_duo.start_server(app)
    assert "ant-typography-actions-start" in dash_duo.find_element(
        "#typography-actions-start .ant-typography-actions"
    ).get_attribute("class")
    dash_duo.find_element("#typography-edit-state .ant-typography-edit").click()
    dash_duo.wait_for_contains_text("#typography-edit-output", '"editing": true')
    editor = dash_duo.wait_for_element(".ant-typography-edit-content textarea")
    editor.send_keys(Keys.CONTROL, "a")
    editor.send_keys("Edited through Dash")
    editor.send_keys(Keys.ENTER)
    dash_duo.wait_for_contains_text("#typography-edit-output", '"editing": false')
    dash_duo.wait_for_contains_text("#typography-edit-output", '"editableText": "Edited through Dash"')

    dash_duo.find_element("#typography-edit-state .ant-typography-edit").click()
    dash_duo.wait_for_contains_text("#typography-edit-output", '"editing": true')
    dash_duo.wait_for_element(".ant-typography-edit-content textarea").send_keys(Keys.ESCAPE)
    dash_duo.wait_for_contains_text("#typography-edit-output", '"editing": false')

    dash_duo.find_element("#typography-copy-state .ant-typography-copy").click()
    dash_duo.wait_for_contains_text("#typography-copy-output", '"type": "copy"')

    dash_duo.find_element("#typography-ellipsis-state .ant-typography-expand").click()
    dash_duo.wait_for_contains_text("#typography-ellipsis-output", '"ellipsisExpanded": true')
    dash_duo.find_element("#typography-ellipsis-toggle").click()
    dash_duo.wait_for_contains_text("#typography-ellipsis-output", '"ellipsisExpanded": false')
    dash_duo.wait_for_contains_text("#typography-ellipsis-output", '"ellipsisVisible": false')
    dash_duo.find_element("#typography-ellipsis-toggle").click()
    dash_duo.wait_for_contains_text("#typography-ellipsis-output", '"ellipsisVisible": true')
    assert_no_browser_errors(dash_duo)


def test_image_preview_is_controlled_by_dash_open_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Open preview", id="controlled-image-button"),
            dac.Image(
                id="controlled-image",
                src=IMAGE_DATA_URI,
                alt="Controlled preview",
                open=False,
                style={"display": "none"},
            ),
            html.Div(id="controlled-image-output"),
        ]
    )

    @app.callback(
        Output("controlled-image", "open"),
        Input("controlled-image-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_preview(_):
        return True

    @app.callback(Output("controlled-image-output", "children"), Input("controlled-image", "open"))
    def show_preview_state(opened):
        return f"open: {bool(opened)}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#controlled-image-output", "open: False")
    assert not [
        element for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-image-preview-wrap") if element.is_displayed()
    ]

    dash_duo.find_element("#controlled-image-button").click()
    dash_duo.wait_for_text_to_equal("#controlled-image-output", "open: True")
    dash_duo.wait_for_element(".ant-image-preview-wrap")
    dash_duo.find_element(".ant-image-preview-close").click()
    dash_duo.wait_for_text_to_equal("#controlled-image-output", "open: False")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: (
            not [
                element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-image-preview-wrap") if element.is_displayed()
            ]
        )
    )
    assert_no_browser_errors(dash_duo)


def test_dropdown_reports_open_click_and_selection_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Dropdown(
                dac.Button("Open menu", id="tested-dropdown-trigger"),
                id="tested-dropdown",
                menu={
                    "items": [
                        {"key": "1", "label": "First item"},
                        {"key": "2", "label": "Second item"},
                    ],
                    "selectable": True,
                },
                open=False,
                trigger=["click"],
            ),
            html.Div(id="tested-dropdown-output"),
        ]
    )

    @app.callback(
        Output("tested-dropdown-output", "children"),
        Input("tested-dropdown", "activeKey"),
        Input("tested-dropdown", "n_clicks"),
        Input("tested-dropdown", "selectedKeys"),
        Input("tested-dropdown", "open"),
        Input("tested-dropdown", "openChangeSource"),
    )
    def show_dropdown_state(active_key, clicks, selected_keys, open_, source):
        return ":".join(
            [
                str(active_key),
                str(clicks),
                ",".join(selected_keys or []),
                str(open_),
                str(source),
            ]
        )

    dash_duo.start_server(app)
    dash_duo.find_element("#tested-dropdown-trigger").click()
    menu_items = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: (
            items
            if len(
                items := [
                    item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item") if item.is_displayed()
                ]
            )
            == 2
            else False
        )
    )
    menu_items[1].click()
    dash_duo.wait_for_text_to_equal("#tested-dropdown-output", "2:1:2:False:menu")
    assert_no_browser_errors(dash_duo)


def test_float_button_group_reports_controlled_open_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="float-button-test-location"),
            dac.Switch(id="float-button-open-control", checked=True),
            html.Div("Outside", id="float-button-outside-target", style={"width": 120, "height": 80}),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="question-outlined")),
                    dac.FloatButton(icon=dac.Icon(icon="setting-outlined")),
                ],
                id="float-button-open-group",
                trigger="click",
                open=True,
                type="primary",
                style={"position": "absolute", "right": 24, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="question-outlined")),
                    dac.FloatButton(icon=dac.Icon(icon="setting-outlined")),
                ],
                id="float-button-uncontrolled-group",
                trigger="click",
                style={"position": "absolute", "right": 88, "bottom": 24},
            ),
            html.Div(id="float-button-open-output"),
            html.Div(id="float-button-uncontrolled-output"),
        ],
        style={"position": "relative", "height": 240},
    )

    @app.callback(
        Output("float-button-open-group", "open"),
        Input("float-button-open-control", "checked"),
    )
    def control_open_state(checked):
        return checked

    @app.callback(
        Output("float-button-open-output", "children"),
        Input("float-button-test-location", "pathname"),
        Input("float-button-open-group", "open"),
    )
    def show_open_state(_pathname, is_open):
        return f"open: {bool(is_open)}"

    @app.callback(
        Output("float-button-uncontrolled-output", "children"),
        Input("float-button-test-location", "pathname"),
        Input("float-button-uncontrolled-group", "open"),
    )
    def show_uncontrolled_state(_pathname, is_open):
        return f"uncontrolled open: {bool(is_open)}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    trigger = dash_duo.wait_for_element("#float-button-open-group", timeout=30)
    group = trigger.find_element(By.XPATH, "..")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    dash_duo.find_element("#float-button-outside-target").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    dash_duo.find_element("#float-button-open-control").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")
    WebDriverWait(dash_duo.driver, 10).until(lambda _driver: len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 1)

    trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")
    dash_duo.find_element("#float-button-outside-target").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")

    uncontrolled_trigger = dash_duo.find_element("#float-button-uncontrolled-group")
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: False")
    uncontrolled_trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: True")
    uncontrolled_trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: False")
    assert_no_browser_errors(dash_duo)


def test_float_button_basic_example_opens_message(dash_duo):
    app = Dash(__name__)
    app.layout = dac.App(float_button_basic())

    @app.callback(
        Output("float-button-basic-output", "children"),
        Input("float-button-basic-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_basic_clicks(n_clicks):
        return dac.Message(f"n_clicks: {n_clicks or 0}", type="success")

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#float-button-basic-trigger", timeout=30).click()
    dash_duo.wait_for_contains_text(".ant-message-notice-title", "n_clicks: 1", timeout=30)
    assert_no_browser_errors(dash_duo)


def test_notification_inherits_app_placement_unless_overridden(dash_duo):
    app = Dash(__name__)
    app.layout = dac.App(
        [
            html.Div(id="notification-test-container"),
            dac.Button("Inherited", id="notification-test-inherited-button"),
            dac.Button("Override", id="notification-test-override-button"),
            dac.Notification(
                id="notification-test-inherited",
                title="Inherited placement",
                operation=None,
                classNames={"root": "notification-test-custom"},
            ),
            dac.Notification(id="notification-test-override", title="Explicit placement", placement="topLeft", operation=None),
        ],
        id="notification-test-app",
        component="section",
        role="main",
        **cast(dict[str, Any], {"data-scope": "notification-test", "aria-label": "Notification example"}),
        notification={"placement": "bottomLeft", "getContainer": "#notification-test-container"},
    )

    @app.callback(
        Output("notification-test-inherited", "operation"),
        Input("notification-test-inherited-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_inherited(_clicks):
        return "open"

    @app.callback(
        Output("notification-test-override", "operation"),
        Input("notification-test-override-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_override(_clicks):
        return "open"

    dash_duo.start_server(app)
    root = dash_duo.wait_for_element("section#notification-test-app")
    assert dash_duo.find_elements(".ant-notification-notice") == []
    assert root.get_attribute("role") == "main"
    assert root.get_attribute("data-scope") == "notification-test"
    assert root.get_attribute("aria-label") == "Notification example"
    dash_duo.wait_for_element("#notification-test-inherited-button").click()
    dash_duo.wait_for_contains_text(
        "#notification-test-container .ant-notification-bottomLeft .notification-test-custom", "Inherited placement"
    )
    dash_duo.find_element("#notification-test-override-button").click()
    dash_duo.wait_for_contains_text("#notification-test-container .ant-notification-topLeft", "Explicit placement")
    assert_no_browser_errors(dash_duo)


def test_notification_component_render_does_not_repeat_identical_notice(dash_duo):
    app = Dash(__name__)
    app.layout = dac.App(
        [
            dac.Button("Open", id="notification-render-open"),
            dac.Button("Update", id="notification-render-update"),
            dac.Fragment(id="notification-render-output"),
        ]
    )

    @app.callback(
        Output("notification-render-output", "children"),
        Input("notification-render-open", "n_clicks"),
        Input("notification-render-update", "n_clicks"),
        prevent_initial_call=True,
    )
    def render_notification(_open, _update):
        title = "Updated" if ctx.triggered_id == "notification-render-update" else "Opened"
        return dac.Notification(title=title, key="notification-render-key", duration=0.3, style={"width": 320})

    dash_duo.start_server(app)
    assert dash_duo.find_elements(".ant-notification-notice") == []
    dash_duo.find_element("#notification-render-open").click()
    dash_duo.wait_for_contains_text(".ant-notification-notice", "Opened")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-notification-notice")) == 0
    )
    dash_duo.find_element("#notification-render-open").click()
    time.sleep(0.5)
    assert dash_duo.find_elements(".ant-notification-notice") == []
    dash_duo.find_element("#notification-render-update").click()
    dash_duo.wait_for_contains_text(".ant-notification-notice", "Updated")
    assert_no_browser_errors(dash_duo)


def test_message_uses_shared_app_instance_for_update_limits_and_destroy(dash_duo):
    app = Dash(__name__)
    app.layout = dac.App(
        [
            dac.Button("A", id="message-test-a"),
            dac.Button("B", id="message-test-b"),
            dac.Button("C", id="message-test-c"),
            dac.Button("Update B", id="message-test-update"),
            dac.Button("Destroy B", id="message-test-destroy-one"),
            dac.Button("Destroy all", id="message-test-destroy-all"),
            dac.Fragment(id="message-test-notices"),
            dac.Fragment(id="message-test-command"),
        ],
        message={"maxCount": 2},
    )

    @app.callback(
        Output("message-test-notices", "children"),
        Input("message-test-a", "n_clicks"),
        Input("message-test-b", "n_clicks"),
        Input("message-test-c", "n_clicks"),
        Input("message-test-update", "n_clicks"),
        State("message-test-notices", "children"),
        prevent_initial_call=True,
    )
    def open_or_update_message(_a, _b, _c, _update, children):
        notices = children if isinstance(children, list) else ([] if children is None else [children])
        configs = {
            "message-test-a": ("Message A", "a"),
            "message-test-b": ("Message B", "b"),
            "message-test-c": ("Message C", "c"),
            "message-test-update": ("Message B updated", "b"),
        }
        triggered_id = ctx.triggered_id
        assert isinstance(triggered_id, str)
        content, message_key = configs[triggered_id]
        remaining = [notice for notice in notices if notice.get("props", {}).get("key") != message_key]
        return [*remaining, dac.Message(content, duration=0, key=message_key)]

    @app.callback(
        Output("message-test-command", "children"),
        Input("message-test-destroy-one", "n_clicks"),
        Input("message-test-destroy-all", "n_clicks"),
        prevent_initial_call=True,
    )
    def destroy_message(one_clicks, all_clicks):
        message_key = "b" if ctx.triggered_id == "message-test-destroy-one" else None
        return dac.Message(operation="destroy", key=message_key) if message_key else dac.Message(operation="destroy")

    dash_duo.start_server(app)
    dash_duo.find_element("#message-test-a").click()
    dash_duo.wait_for_contains_text(".ant-message-notice-title", "Message A")
    assert dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice-icon") == []

    dash_duo.find_element("#message-test-b").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice")) == 2
    )
    dash_duo.find_element("#message-test-c").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: "Message A" not in driver.find_element(By.CSS_SELECTOR, ".ant-message").text
    )
    assert "Message B" in dash_duo.find_element(".ant-message").text
    assert "Message C" in dash_duo.find_element(".ant-message").text

    dash_duo.find_element("#message-test-update").click()
    dash_duo.wait_for_contains_text(".ant-message", "Message B updated")
    assert len(dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice")) == 2

    dash_duo.find_element("#message-test-destroy-one").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: "Message B updated" not in driver.find_element(By.CSS_SELECTOR, ".ant-message").text
    )
    dash_duo.driver.execute_script("arguments[0].click()", dash_duo.find_element("#message-test-destroy-all"))
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice")) == 0
    )
    assert_no_browser_errors(dash_duo)


def test_message_config_uses_a_dedicated_configured_instance(dash_duo):
    app = Dash(__name__)
    app.layout = dac.App(
        [
            dac.Button("Open", id="message-config-test-open"),
            dac.Message(
                id="message-config-test-notice",
                duration=0,
                config={"maxCount": 2, "rtl": True, "stack": False, "top": 72},
            ),
        ]
    )

    @app.callback(
        Output("message-config-test-notice", "content"),
        Input("message-config-test-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_configured_message(n_clicks):
        return f"Configured {n_clicks}"

    dash_duo.start_server(app)
    trigger = dash_duo.wait_for_element("#message-config-test-open")
    for click_count in range(1, 4):
        trigger.click()
        dash_duo.wait_for_contains_text(".ant-message", f"Configured {click_count}")

    notices = dash_duo.find_elements(".ant-message-notice")
    assert len(notices) == 2
    assert "Configured 1" not in dash_duo.find_element(".ant-message").text
    holder = dash_duo.find_element(".ant-message")
    assert "ant-message-rtl" in holder.get_attribute("class").split()
    assert holder.value_of_css_property("top") == "72px"
    assert_no_browser_errors(dash_duo)


def test_message_renders_all_status_types(dash_duo):
    message_types = ("success", "error", "warning", "info")
    app = Dash(__name__)
    app.layout = dac.App(
        [
            dac.Message(
                message_type,
                type=message_type,
                duration=30,
                key=str(uuid.uuid4()),
            )
            for message_type in message_types
        ]
    )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice")) == len(message_types)
    )
    for message_type in message_types:
        assert dash_duo.driver.find_elements(
            By.CSS_SELECTOR,
            f".ant-message-notice-icon-{message_type}",
        )
    assert_no_browser_errors(dash_duo)


def test_float_button_accepts_tooltip_configuration(dash_duo):
    app = Dash(__name__)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.layout = dac.FloatButton(
        id="configured-float-button",
        icon=dac.Icon(icon="file-text-outlined"),
        tooltip={"title": "Documents", "placement": "left", "color": "#1677ff"},
    )
    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#configured-float-button", timeout=30)
    ActionChains(dash_duo.driver).move_to_element(button).perform()
    dash_duo.wait_for_contains_text(".ant-tooltip", "Documents", timeout=10)
    tooltip = dash_duo.find_element(".ant-tooltip")
    assert "ant-tooltip-placement-left" in tooltip.get_attribute("class")
    assert dash_duo.find_element(".ant-tooltip-container").value_of_css_property("background-color") == "rgba(22, 119, 255, 1)"
    assert_no_browser_errors(dash_duo)


def test_float_button_debounces_rapid_clicks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.FloatButton(
                id="debounced-float-button",
                debounce=200,
                style={"position": "static"},
            ),
            html.Div(id="debounced-float-button-output"),
        ]
    )

    @app.callback(
        Output("debounced-float-button-output", "children"),
        Input("debounced-float-button", "n_clicks"),
    )
    def show_clicks(n_clicks):
        return str(n_clicks or 0)

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#debounced-float-button", timeout=30)
    dash_duo.driver.execute_script(
        "arguments[0].click(); arguments[0].click(); arguments[0].click();",
        button,
    )
    dash_duo.wait_for_text_to_equal("#debounced-float-button-output", "1")
    time.sleep(0.3)
    dash_duo.wait_for_text_to_equal("#debounced-float-button-output", "1")
    assert_no_browser_errors(dash_duo)


def test_float_button_components_report_clicks_without_function_props(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.FloatButton(id="plain-float-button", style={"position": "static"}),
            dac.FloatButtonGroup(
                [dac.FloatButton(), dac.FloatButton()],
                id="plain-float-button-group",
                trigger="click",
                style={"position": "static"},
            ),
            dac.BackTop(
                id="plain-back-top",
                visibilityHeight=0,
                style={"position": "static"},
            ),
            html.Div(id="plain-float-buttons-output"),
        ]
    )

    @app.callback(
        Output("plain-float-buttons-output", "children"),
        Input("plain-float-button", "n_clicks"),
        Input("plain-float-button-group", "n_clicks"),
        Input("plain-back-top", "n_clicks"),
    )
    def show_clicks(float_clicks, group_clicks, back_top_clicks):
        return f"{float_clicks or 0}:{group_clicks or 0}:{back_top_clicks or 0}"

    dash_duo.start_server(app)
    dash_duo.find_element("#plain-float-button").click()
    dash_duo.find_element("#plain-float-button-group").click()
    dash_duo.find_element("#plain-back-top").click()
    dash_duo.wait_for_text_to_equal("#plain-float-buttons-output", "1:1:1")
    assert_no_browser_errors(dash_duo)


def test_navigation_items_use_dash_client_side_routing(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="navigation-location", refresh="callback-nav"),
            dac.Menu(
                id="navigation-menu",
                mode="horizontal",
                items=[
                    {
                        "key": "menu-link",
                        "label": "Menu destination",
                        "href": "/menu-destination",
                    }
                ],
            ),
            dac.Breadcrumb(
                id="navigation-breadcrumb",
                items=[
                    {
                        "key": "breadcrumb-link",
                        "title": "Breadcrumb :page",
                        "href": "/breadcrumb-:page",
                    }
                ],
                params={"page": "destination"},
            ),
            dac.Dropdown(
                dac.Button("Dropdown navigation", id="navigation-dropdown-trigger"),
                menu={
                    "items": [
                        {
                            "key": "dropdown-link",
                            "label": "Dropdown destination",
                            "href": "/dropdown-destination",
                        }
                    ]
                },
                trigger=["click"],
            ),
            html.Div(id="navigation-pathname"),
        ]
    )

    @app.callback(Output("navigation-pathname", "children"), Input("navigation-location", "pathname"))
    def show_pathname(pathname):
        return pathname

    dash_duo.start_server(app)
    dash_duo.driver.execute_script("window.__dashNavigationMarker = 'mounted';")

    dash_duo.find_element("#navigation-menu .ant-menu-item").click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/menu-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"

    dash_duo.find_element("#navigation-breadcrumb a").click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/breadcrumb-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"

    dash_duo.find_element("#navigation-dropdown-trigger").click()
    dropdown_link = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item") if element.is_displayed()),
            False,
        )
    )
    assert isinstance(dropdown_link, WebElement)
    dropdown_link.click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/dropdown-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"
    assert_no_browser_errors(dash_duo)


def test_react_runtime_overlays_slider_and_carousel(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Select(
                id="react-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                style={"width": 200},
            ),
            dac.DatePicker(id="react-date", style={"width": 200}),
            dac.Slider(id="react-slider", value=20, style={"width": 240}),
            dac.Carousel(
                [html.Div("First slide"), html.Div("Second slide")],
                id="react-carousel",
                arrows=True,
                style={"width": 320},
            ),
            html.Pre(id="react-slider-state"),
        ]
    )

    @app.callback(Output("react-slider-state", "children"), Input("react-slider", "value"))
    def show_slider_value(value):
        return str(value)

    dash_duo.start_server(app)
    expected_react_version = os.environ.get("REACT_VERSION", "18.3.1")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script("return window.React && window.React.version") == expected_react_version,
    )

    select = dash_duo.wait_for_element("#react-select", timeout=10)
    select.click()
    select_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-dropdown") if element.is_displayed()),
            False,
        ),
    )
    select_geometry = dash_duo.driver.execute_script(
        """
        const trigger = arguments[0].getBoundingClientRect();
        const popup = arguments[1].getBoundingClientRect();
        return {
            trigger: {top: trigger.top, left: trigger.left, right: trigger.right},
            popup: {top: popup.top, left: popup.left, right: popup.right, width: popup.width},
        };
        """,
        select,
        select_popup,
    )
    assert select_geometry["popup"]["width"] > 0
    assert select_geometry["popup"]["top"] >= select_geometry["trigger"]["top"]
    assert select_geometry["popup"]["left"] < select_geometry["trigger"]["right"]
    assert select_geometry["popup"]["right"] > select_geometry["trigger"]["left"]

    dash_duo.find_elements(".ant-select-item-option")[1].click()
    date_picker = dash_duo.find_element("#react-date")
    date_picker.click()
    date_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown") if element.is_displayed()),
            False,
        ),
    )
    date_geometry = dash_duo.driver.execute_script(
        """
        const trigger = arguments[0].getBoundingClientRect();
        const popup = arguments[1].getBoundingClientRect();
        return {
            trigger: {top: trigger.top, left: trigger.left, right: trigger.right},
            popup: {top: popup.top, left: popup.left, right: popup.right, width: popup.width},
        };
        """,
        date_picker,
        date_popup,
    )
    assert date_geometry["popup"]["width"] > 0
    assert date_geometry["popup"]["top"] >= date_geometry["trigger"]["top"]
    assert date_geometry["popup"]["left"] < date_geometry["trigger"]["right"]
    assert date_geometry["popup"]["right"] > date_geometry["trigger"]["left"]

    slider_handle = dash_duo.find_element("#react-slider .ant-slider-handle")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(slider_handle, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: float(dash_duo.find_element("#react-slider-state").text) > 20,
    )

    dash_duo.find_element("#react-carousel .slick-next").click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: "Second slide" in dash_duo.find_element("#react-carousel .slick-current").text,
    )
    assert_no_browser_errors(dash_duo)


def test_data_entry_components_emit_callback_values(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Input(id="entry-input", value=""),
            dac.InputNumber(id="entry-number", value=1),
            dac.Checkbox("Accept", id="entry-checkbox", checked=False),
            dac.RadioGroup(
                id="entry-radio",
                options=[{"label": "Alpha", "value": "alpha"}, {"label": "Beta", "value": "beta"}],
                value="alpha",
            ),
            dac.Segmented(id="entry-segmented", options=["One", "Two"], value="One"),
            dac.Select(
                id="entry-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                value="one",
                style={"width": 180},
            ),
            dac.Switch(id="entry-switch", checked=False),
            dac.Slider(id="entry-slider", value=20, style={"width": 240}),
            dac.Button("Submit", id="entry-button"),
            html.Pre(id="entry-state"),
        ]
    )

    @app.callback(
        Output("entry-state", "children"),
        Input("entry-input", "value"),
        Input("entry-number", "value"),
        Input("entry-checkbox", "checked"),
        Input("entry-radio", "value"),
        Input("entry-segmented", "value"),
        Input("entry-select", "value"),
        Input("entry-switch", "checked"),
        Input("entry-slider", "value"),
        Input("entry-button", "n_clicks"),
    )
    def show_entry_state(text, number, checked, radio, segmented, selected, switched, slider, clicks):
        return json.dumps(
            {
                "text": text,
                "number": number,
                "checked": checked,
                "radio": radio,
                "segmented": segmented,
                "selected": selected,
                "switched": switched,
                "slider": slider,
                "clicks": clicks,
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#entry-state", '"text": ""')

    text_input = dash_duo.find_element("#entry-input")
    text_input.send_keys("Dash")
    dash_duo.wait_for_contains_text("#entry-state", '"text": "Dash"')

    number_input = dash_duo.find_element("#entry-number")
    number_input.send_keys(Keys.CONTROL, "a")
    number_input.send_keys("7")
    number_input.send_keys(Keys.ENTER)
    dash_duo.wait_for_contains_text("#entry-state", '"number": 7')

    dash_duo.find_element("#entry-checkbox").click()
    dash_duo.wait_for_contains_text("#entry-state", '"checked": true')

    dash_duo.find_elements("#entry-radio .ant-radio-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"radio": "beta"')

    dash_duo.find_elements("#entry-segmented .ant-segmented-item")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"segmented": "Two"')

    dash_duo.find_element("#entry-select").click()
    dash_duo.find_elements(".ant-select-item-option")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"selected": "two"')

    dash_duo.find_element("#entry-switch").click()
    dash_duo.wait_for_contains_text("#entry-state", '"switched": true')

    slider_handle = dash_duo.find_element("#entry-slider .ant-slider-handle")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(slider_handle, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: json.loads(dash_duo.find_element("#entry-state").text)["slider"] > 20,
    )

    dash_duo.find_element("#entry-button").click()
    dash_duo.wait_for_contains_text("#entry-state", '"clicks": 1')
    assert_no_browser_errors(dash_duo)


def test_checkbox_group_options_and_children_emit_array_values(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src" / "assets"))
    app.layout = html.Div(
        [
            dac.CheckboxGroup(
                id="checkbox-options-group",
                options=["Apple", "Pear", "Orange"],
                value=["Apple"],
            ),
            dac.CheckboxGroup(
                [
                    dac.Checkbox("A", value="A"),
                    dac.Checkbox("B", value="B"),
                    dac.Checkbox("C", value="C"),
                ],
                id="checkbox-children-group",
                value=[],
            ),
            dac.Checkbox(
                "Semantic",
                id="checkbox-semantic-function",
                checked=True,
                classNames={"function": "checkbox.semanticClassNames"},
            ),
            html.Pre(id="checkbox-groups-state"),
        ]
    )

    @app.callback(
        Output("checkbox-groups-state", "children"),
        Input("checkbox-options-group", "value"),
        Input("checkbox-children-group", "value"),
    )
    def show_checkbox_groups(options_value, children_value):
        return json.dumps({"options": options_value, "children": children_value}, sort_keys=True)

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"options": ["Apple"]')

    dash_duo.find_elements("#checkbox-options-group .ant-checkbox-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"options": ["Apple", "Pear"]')

    dash_duo.find_elements("#checkbox-children-group .ant-checkbox-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"children": ["B"]')

    dash_duo.find_elements("#checkbox-children-group .ant-checkbox-wrapper")[2].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"children": ["B", "C"]')
    semantic_root = dash_duo.find_element("#checkbox-semantic-function").find_element(By.XPATH, "ancestor::label")
    assert "rounded-md" in semantic_root.get_attribute("class")
    assert_no_browser_errors(dash_duo)


def test_navigation_and_data_display_callbacks(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Menu(
                id="nav-menu",
                mode="horizontal",
                selectedKeys=["one"],
                items=[{"key": "one", "label": "One"}, {"key": "two", "label": "Two"}],
            ),
            dac.Pagination(id="nav-pagination", current=1, total=50),
            dac.Steps(
                id="nav-steps",
                current=0,
                clickable=True,
                items=[{"title": "One"}, {"title": "Two"}],
            ),
            dac.Tabs(
                id="nav-tabs",
                activeKey="one",
                items=[
                    {"key": "one", "label": "One", "children": "First"},
                    {"key": "two", "label": "Two", "children": "Second"},
                ],
            ),
            dac.Collapse(
                id="nav-collapse",
                activeKey=[],
                items=[{"key": "one", "label": "Panel", "children": "Panel content"}],
            ),
            dac.Table(
                id="display-table",
                columns=[{"title": "Name", "dataIndex": "name"}],
                dataSource=[{"key": "one", "name": "Dash"}],
                rowSelection={},
                selectedRowKeys=[],
                pagination=False,
            ),
            dac.Tree(
                id="display-tree",
                treeData=[{"key": "one", "title": "Node one"}],
                selectedKeys=[],
            ),
            dac.CheckableTag("Tag", id="display-tag", checked=False),
            html.Pre(id="navigation-state"),
        ]
    )

    @app.callback(
        Output("navigation-state", "children"),
        Input("nav-menu", "selectedKeys"),
        Input("nav-pagination", "current"),
        Input("nav-steps", "current"),
        Input("nav-tabs", "activeKey"),
        Input("nav-collapse", "activeKey"),
        Input("display-table", "selectedRowKeys"),
        Input("display-tree", "selectedKeys"),
        Input("display-tag", "checked"),
    )
    def show_navigation_state(menu, page, step, tab, collapse, rows, nodes, tag):
        return json.dumps(
            {
                "menu": menu,
                "page": page,
                "step": step,
                "tab": tab,
                "collapse": collapse,
                "rows": rows,
                "nodes": nodes,
                "tag": tag,
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#navigation-state", '"page": 1')

    dash_duo.find_elements("#nav-menu .ant-menu-item")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"menu": ["two"]')

    dash_duo.find_element(".ant-pagination-item-2").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"page": 2')

    dash_duo.find_elements("#nav-steps .ant-steps-item")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"step": 1')

    dash_duo.find_elements("#nav-tabs .ant-tabs-tab")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"tab": "two"')

    dash_duo.find_element(".ant-collapse-header").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"collapse": ["one"]')

    table_checkbox = dash_duo.find_element("#display-table .ant-table-row .ant-checkbox-input")
    dash_duo.driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
        table_checkbox,
    )
    table_checkbox.click()
    dash_duo.wait_for_contains_text("#navigation-state", '"rows": ["one"]')

    dash_duo.find_element(".ant-tree-node-content-wrapper").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"nodes": ["one"]')

    dash_duo.find_element("#display-tag").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"tag": true')
    assert_no_browser_errors(dash_duo)


def test_feedback_component_callbacks(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Button("Open modal", id="open-modal"),
            dac.Button("Open drawer", id="open-drawer"),
            dac.Popconfirm(
                dac.Button("Delete", id="popconfirm-trigger"),
                id="feedback-popconfirm",
                title="Confirm deletion?",
                okText="Confirm",
                open=False,
            ),
            dac.Modal("Modal body", id="feedback-modal", title="Modal title", open=False),
            dac.Drawer("Drawer body", id="feedback-drawer", title="Drawer title", open=False),
            html.Pre(id="feedback-state"),
        ]
    )

    @app.callback(
        Output("feedback-modal", "open"),
        Output("feedback-drawer", "open"),
        Input("open-modal", "n_clicks"),
        Input("open-drawer", "n_clicks"),
        Input("feedback-modal", "n_confirm"),
        Input("feedback-modal", "n_cancel"),
        Input("feedback-drawer", "n_close"),
        State("feedback-modal", "open"),
        State("feedback-drawer", "open"),
        prevent_initial_call=True,
    )
    def control_overlays(
        _modal_clicks,
        _drawer_clicks,
        _modal_confirm,
        _modal_cancel,
        _drawer_close,
        modal_open,
        drawer_open,
    ):
        if ctx.triggered_id == "open-modal":
            return True, drawer_open
        if ctx.triggered_id == "open-drawer":
            return modal_open, True
        if ctx.triggered_id == "feedback-modal":
            return False, drawer_open
        if ctx.triggered_id == "feedback-drawer":
            return modal_open, False
        return modal_open, drawer_open

    @app.callback(
        Output("feedback-state", "children"),
        Input("feedback-modal", "n_confirm"),
        Input("feedback-modal", "n_cancel"),
        Input("feedback-modal", "n_after_close"),
        Input("feedback-drawer", "n_close"),
        Input("feedback-popconfirm", "n_confirm"),
        Input("feedback-popconfirm", "n_cancel"),
    )
    def show_feedback_state(
        modal_confirm,
        modal_cancel,
        modal_after_close,
        drawer_close,
        n_confirm,
        n_cancel,
    ):
        return json.dumps(
            {
                "modal": {
                    "n_confirm": modal_confirm,
                    "n_cancel": modal_cancel,
                    "n_after_close": modal_after_close,
                },
                "drawer": {"n_close": drawer_close},
                "popconfirm": {
                    "n_confirm": n_confirm,
                    "n_cancel": n_cancel,
                },
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.find_element("#open-modal").click()
    dash_duo.wait_for_text_to_equal(".ant-modal-title", "Modal title")
    dash_duo.find_element(".ant-modal .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"n_after_close": 1')

    dash_duo.find_element("#open-drawer").click()
    dash_duo.wait_for_text_to_equal(".ant-drawer-title", "Drawer title")
    drawer_close = dash_duo.find_element(".ant-drawer-close")
    dash_duo.driver.execute_script("arguments[0].click()", drawer_close)
    dash_duo.wait_for_contains_text("#feedback-state", '"n_close": 1')

    dash_duo.find_element("#popconfirm-trigger").click()
    dash_duo.wait_for_text_to_equal(".ant-popconfirm-title", "Confirm deletion?")
    dash_duo.find_element(".ant-popconfirm .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"n_confirm": 1')

    dash_duo.find_element("#popconfirm-trigger").click()
    dash_duo.wait_for_text_to_equal(".ant-popconfirm-title", "Confirm deletion?")
    dash_duo.find_element(".ant-popconfirm .ant-btn-default").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"n_cancel": 1')
    assert_no_browser_errors(dash_duo)


def test_modal_stays_open_while_async_confirmation_is_running(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Open", id="async-modal-open"),
            dac.Modal("Submitting...", id="async-modal", open=False),
        ]
    )

    @app.callback(
        Output("async-modal", "open"),
        Input("async-modal-open", "n_clicks"),
        Input("async-modal", "n_confirm"),
        running=[(Output("async-modal", "confirmLoading"), True, False)],
        prevent_initial_call=True,
    )
    def control_async_modal(open_clicks, confirms):
        if ctx.triggered_id == "async-modal-open":
            return True
        if confirms:
            time.sleep(1)
        return False

    dash_duo.start_server(app)
    dash_duo.find_element("#async-modal-open").click()
    dash_duo.wait_for_element(".ant-modal")
    dash_duo.find_element(".ant-modal .ant-btn-primary").click()
    dash_duo.wait_for_element(".ant-modal .ant-btn-loading")
    assert dash_duo.find_element(".ant-modal").is_displayed()
    WebDriverWait(dash_duo.driver, 3).until(
        lambda driver: (
            not driver.find_elements(By.CSS_SELECTOR, ".ant-modal")
            or not driver.find_element(By.CSS_SELECTOR, ".ant-modal").is_displayed()
        )
    )
    assert_no_browser_errors(dash_duo)


def test_event_source_fast_stream_and_top_progress(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)

    @app.server.route("/test-fast-events")
    def test_fast_events():
        payload = "".join(f"id: {index}\ndata: token-{index}\n\n" for index in range(5))
        return Response(payload, mimetype="text/event-stream")

    app.layout = html.Div(
        [
            dac.EventSource(
                id="stream",
                url="/test-fast-events",
                immediate=False,
                operation=None,
                streamDataThrottle=5,
            ),
            dac.Button("Start stream", id="start-stream"),
            dac.Button("Start progress", id="start-progress"),
            dac.TopProgress(id="progress", spinning=False),
            html.Pre(id="stream-state"),
        ]
    )

    @app.callback(
        Output("stream", "operation"),
        Input("start-stream", "n_clicks"),
        prevent_initial_call=True,
    )
    def start_stream(_clicks):
        return "open"

    @app.callback(
        Output("progress", "spinning"),
        Input("start-progress", "n_clicks"),
        State("progress", "spinning"),
        prevent_initial_call=True,
    )
    def toggle_progress(_clicks, spinning):
        return not spinning

    @app.callback(
        Output("stream-state", "children"),
        Input("stream", "streamData"),
        Input("stream", "message"),
        Input("progress", "spinning"),
    )
    def show_stream_state(stream_data, message, spinning):
        return json.dumps({"data": stream_data, "message": message, "spinning": spinning}, sort_keys=True)

    dash_duo.start_server(app)
    dash_duo.find_element("#start-stream").click()
    dash_duo.wait_for_contains_text("#stream-state", '"data": "token-4"', timeout=10)
    dash_duo.wait_for_contains_text(
        "#stream-state",
        '"data": "token-0token-1token-2token-3token-4"',
        timeout=10,
    )

    dash_duo.find_element("#start-progress").click()
    dash_duo.wait_for_element("#nprogress")
    dash_duo.wait_for_contains_text("#stream-state", '"spinning": true')
    dash_duo.find_element("#start-progress").click()
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: not driver.find_elements(By.ID, "nprogress"))
    dash_duo.wait_for_contains_text("#stream-state", '"spinning": false')
    assert_no_browser_errors(dash_duo)


def test_top_progress_tracks_wrapped_callback_and_renders_visible_top_bar(dash_duo):
    app = Dash(__name__)
    app.layout = dac.TopProgress(
        [
            dac.Button("Load data", id="load-data"),
            html.Div(id="loaded-data"),
        ],
        id="top-progress",
        color="#ff4d4f",
        height=3,
        showSpinner=False,
    )

    @app.callback(Output("loaded-data", "children"), Input("load-data", "n_clicks"), prevent_initial_call=True)
    def load_data(_clicks):
        time.sleep(0.6)
        return "Loaded"

    dash_duo.start_server(app)
    dash_duo.find_element("#load-data").click()
    bar = dash_duo.wait_for_element("#nprogress .bar", timeout=5)

    bar_style = dash_duo.driver.execute_script(
        """
        const bar = arguments[0];
        const style = window.getComputedStyle(bar);
        const rect = bar.getBoundingClientRect();
        return {
            position: style.position,
            top: rect.top,
            height: rect.height,
            width: rect.width,
            backgroundColor: style.backgroundColor,
            opacity: Number(style.opacity),
        };
        """,
        bar,
    )
    assert bar_style["position"] == "fixed"
    assert abs(bar_style["top"]) < 1
    assert bar_style["height"] == 3
    assert bar_style["width"] > 0
    assert bar_style["backgroundColor"] == "rgb(255, 77, 79)"
    assert bar_style["opacity"] > 0

    dash_duo.wait_for_text_to_equal("#loaded-data", "Loaded", timeout=5)
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: not driver.find_elements(By.ID, "nprogress"))
    assert_no_browser_errors(dash_duo)
