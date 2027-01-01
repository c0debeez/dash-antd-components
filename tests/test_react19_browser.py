"""Exercise React 19 with the actual Dash renderer and lazy component bundles."""

import base64
import os

import pytest
from dash import Dash, Input, Output, State, dcc, html

import dash_antd_components as dac
from tests.browser_server import start_react19_app

pytestmark = pytest.mark.skipif(os.getenv("DAC_BROWSER_TESTS") != "1", reason="Run pnpm run test:browser")


def test_lazy_placeholders_respect_layout(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ViewTransition(id="controller"),
            dac.Card(id="hidden-card", style={"display": "none"}),
            dac.Highlight(id="hidden-code", code="hidden", hidden=True),
            dac.Markdown(id="hidden-text", content="hidden", style={"display": "none"}),
            dac.Card(id="floating", style={"position": "absolute", "width": 100, "height": 70}),
            dac.Highlight(id="code", code="x", style={"height": 90}),
            html.Div("End", id="end"),
        ],
        id="container",
    )
    driver = dash_duo.driver
    # Hold only lazy chunks so the first assertion runs before Suspense resolves.
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
        const append = Node.prototype.appendChild;
        const pending = [];
        Node.prototype.appendChild = function (child) {
            if (child.tagName === "SCRIPT" && child.src.includes("/async-")) {
                pending.push(() => append.call(this, child));
                return child;
            }
            return append.call(this, child);
        };
        window.releaseChunks = () => {
            Node.prototype.appendChild = append;
            pending.forEach(load => load());
        };
    """
        },
    )
    start_react19_app(dash_duo, app)
    dash_duo.wait_for_element("#end")
    assert driver.execute_script("""
        const root = document.querySelector("#container");
        return [...root.querySelectorAll("[data-dac-async-placeholder]")].map(
            el => [el.dataset.dacAsyncPlaceholder, el.offsetHeight, getComputedStyle(el).position]
        );
    """) == [["Card", 70, "absolute"], ["Highlight", 90, "static"]]
    assert (
        driver.execute_script("""
        return document.querySelector("#end").offsetTop - document.querySelector("#container").offsetTop;
    """)
        == 90
    )
    driver.execute_script("window.releaseChunks()")
    dash_duo.wait_for_element("#code code")
    dash_duo.wait_for_element("#floating")
    assert driver.execute_script('return document.querySelector("#hidden-code").offsetHeight') == 0
    assert not dash_duo.get_logs()


def test_typography_and_selection_rerenders(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Text("Example", id="sample", copyable=True),
            html.Div(id="copies"),
            html.Div(
                dac.Select(
                    id="tags",
                    mode="multiple",
                    options=[
                        {"value": "a", "label": "Alpha"},
                        {"value": "b", "label": "Beta"},
                    ],
                    value=["a"],
                ),
                id="tag-container",
            ),
            html.Div(
                dac.TreeSelect(
                    id="tree",
                    multiple=True,
                    treeData=[
                        {"key": "a", "value": "a", "title": "Alpha"},
                        {"key": "b", "value": "b", "title": "Beta"},
                    ],
                    value=["a"],
                ),
                id="tree-container",
            ),
        ]
    )

    @app.callback(Output("copies", "children"), Input("sample", "n_copy"))
    def show_count(count):
        return str(count or 0)

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    driver.execute_script("Object.defineProperty(navigator,'clipboard',{value:{writeText: async () => {}}})")
    dash_duo.wait_for_element("#sample .ant-typography-copy").click()
    dash_duo.wait_for_text_to_equal("#copies", "1")
    driver.execute_script("dash_clientside.set_props('sample', {n_copy: 20})")
    dash_duo.wait_for_text_to_equal("#copies", "20")
    dash_duo.wait_for_element("#sample .ant-typography-copy").click()
    dash_duo.wait_for_text_to_equal("#copies", "21")
    for name, container in [("tags", "#tag-container"), ("tree", "#tree-container")]:
        root = dash_duo.wait_for_element(container)
        WebDriverWait(driver, 5).until(lambda _, node=root: "Alpha" in node.text)
        driver.execute_script("dash_clientside.set_props(arguments[0], {value:['b']})", name)
        WebDriverWait(driver, 5).until(lambda _, node=root: "Beta" in node.text and "Alpha" not in node.text)
    assert not dash_duo.get_logs()


def test_controlled_updates_keep_focus_and_discard_pending_edits(dash_duo):
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Store(id="server"),
            dac.Input(id="draft", value="", debounce=True),
            dac.Switch(id="toggle", checked=False, value=False),
            html.Div(id="observed"),
        ]
    )

    @app.callback(Output("draft", "value"), Input("server", "data"), prevent_initial_call=True)
    def replace(value):
        return value

    @app.callback(Output("observed", "children"), Input("draft", "value"))
    def show(value):
        return value or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    field = dash_duo.wait_for_element("#draft")
    field.send_keys("pending")
    driver.execute_script("dash_clientside.set_props('server', {data: 'committed'})")
    dash_duo.wait_for_text_to_equal("#observed", "committed")
    assert driver.switch_to.active_element == field
    assert field.get_property("value") == "committed"
    field.send_keys(Keys.TAB)
    toggle = dash_duo.wait_for_element("#toggle")
    wait = WebDriverWait(driver, 5)
    for update, expected in [
        ({"value": True}, "true"),
        ({"className": "updated"}, "true"),
        ({"checked": True, "value": False}, "true"),
        ({"checked": False}, "false"),
    ]:
        driver.execute_script("dash_clientside.set_props('toggle', arguments[0])", update)
        if "className" in update:
            wait.until(lambda _: "updated" in toggle.get_attribute("class").split())
        wait.until(lambda _, state=expected: toggle.get_attribute("aria-checked") == state)
    assert field.get_property("value") == "committed"
    assert dash_duo.find_element("#observed").text == "committed"
    assert not dash_duo.get_logs()


def test_react19_host_callbacks_and_persistence(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Input(id="name", persistence=True, persistence_type="session"),
            html.Div(id="echo"),
            dac.Chart(
                id="bars",
                responsive=True,
                style={"width": 350},
                **{"aria-label": "Population", "data-test": "chart"},
                options={
                    "type": "interval",
                    "data": [{"x": "A", "y": 1}],
                    "encode": {"x": "x", "y": "y"},
                    "animate": False,
                },
            ),
        ]
    )

    @app.callback(Output("echo", "children"), Input("name", "value"))
    def echo(value):
        return value or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_element("#name").send_keys("React")
    dash_duo.wait_for_text_to_equal("#echo", "React")
    driver.refresh()
    dash_duo.wait_for_text_to_equal("#echo", "React")
    canvas = dash_duo.wait_for_element("#bars canvas")
    assert canvas.size["width"] > 0 and canvas.size["height"] > 0
    dash_duo.wait_for_element('#bars[aria-label="Population"][data-test="chart"]')
    driver.execute_script("window.dash_clientside.set_props('bars', {style: {width: 220}})")
    WebDriverWait(driver, 8).until(
        lambda browser: browser.execute_script("return document.querySelector('#bars canvas')?.clientWidth === 220")
    )
    assert not dash_duo.get_logs()


def test_overlapping_modal_confirmations(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div([dac.ModalConfirm(id="confirm", title="Confirm", open=True), html.Div(id="count")])

    @app.callback(Output("count", "children"), Input("confirm", "n_confirm"))
    def count(value):
        return str(value or 0)

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    selector = ".ant-modal-confirm .ant-btn-primary"
    dash_duo.wait_for_element(selector)
    driver.execute_script("dash_clientside.set_props('confirm', {open:true})")
    WebDriverWait(driver, 5).until(lambda d: len(d.find_elements("css selector", selector)) == 2)
    driver.execute_script("document.querySelectorAll(arguments[0]).forEach(button => button.click())", selector)
    dash_duo.wait_for_text_to_equal("#count", "2")
    assert not dash_duo.get_logs()


def test_motion_token_timing_interaction_and_disable(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Motion(
            html.Button("Focus", id="focus"),
            id="motion",
            whileFocus={"opacity": 0.5},
            animation="fadeUp",
        ),
        id="provider",
        theme={"token": {"motionDurationSlow": "10s"}},
    )
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_element("#focus")
    assert driver.execute_script(
        "return document.querySelector('#motion > div').getAnimations()[0]?.effect.getTiming().duration"
    ) == 10000
    driver.execute_script("document.querySelector('#focus').focus()")
    WebDriverWait(driver, 3).until(lambda d: d.execute_script(
        "return getComputedStyle(document.querySelector('#motion > div')).opacity === '0.5'"
    ))
    driver.execute_script("""
        dash_clientside.set_props('provider', {theme:{token:{motion:false}}});
        dash_clientside.set_props('motion', {visible:false, duration:10000});
    """)
    WebDriverWait(driver, 3).until(lambda d: d.execute_script("return document.querySelector('#motion').hidden"))
    assert not dash_duo.get_logs()


def test_motion_group_reorders_without_remounting(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div([
        dac.MotionGroup(["A", "B", "C"], id="list", itemKeys=["a", "b", "c"], layout=True, appear=False),
        html.Div(id="completed"),
        dac.Motion(dac.Input(id="draft"), id="panel", animation="collapse", duration=80),
    ])
    app.clientside_callback("count => String(count || 0)", Output("completed", "children"), Input("list", "n_complete"))
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 6)
    first = dash_duo.wait_for_element("#list > div")
    driver.execute_script("dash_clientside.set_props('list', {children:['C','A','D'],itemKeys:['c','a','d']})")
    dash_duo.wait_for_text_to_equal("#completed", "1")
    assert first == driver.find_element("css selector", "#list > div:nth-child(2)")
    assert not driver.execute_script("return document.querySelector('body > [inert]')")
    draft = dash_duo.wait_for_element("#draft")
    draft.send_keys("keep")
    driver.execute_script("""
        dash_clientside.set_props('list', {replay:1});
        dash_clientside.set_props('panel', {replay:1, duration:500});
    """)
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#panel > div').getAnimations().some(a => a.effect.getTiming().duration === 500)"
    ))
    dash_duo.wait_for_text_to_equal("#completed", "2")
    assert first == driver.find_element("css selector", "#list > div:nth-child(2)")
    assert draft.get_attribute("value") == "keep"
    driver.execute_script("dash_clientside.set_props('panel', {visible:false})")
    wait.until(lambda d: d.execute_script("return document.querySelector('#panel').hidden"))
    driver.execute_script("dash_clientside.set_props('panel', {visible:true})")
    wait.until(lambda _: draft.is_displayed())
    assert draft.get_attribute("value") == "keep"
    assert not dash_duo.get_logs()


def test_chart_initial_export_request(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "</head>",
        """<script>
        window.downloads = [];
        HTMLAnchorElement.prototype.click = function() { window.downloads.push(this.download); };
        </script></head>""",
    )
    app.layout = dac.Chart(
        id="chart",
        options={"type": "interval", "data": [{"x": "a", "y": 2}], "encode": {"x": "x", "y": "y"}, "animate": False},
        exportRequest={"requestId": 1, "filename": "first"},
    )
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 10)
    wait.until(lambda d: d.execute_script("return window.downloads") == ["first.png"])
    driver.execute_script("""
        dash_clientside.set_props('chart', {
            options: {type:'interval', data:[{x:'b', y:4}], encode:{x:'x', y:'y'}, animate:false},
            exportRequest: {requestId:2, filename:'second'}
        })
    """)
    wait.until(lambda d: d.execute_script("return window.downloads") == ["first.png", "second.png"])
    assert not dash_duo.get_logs()


@pytest.mark.parametrize("check_props", [True, False])
def test_img_crop_preserves_upload_callbacks(dash_duo, tmp_path, monkeypatch, check_props):
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support import expected_conditions as ec
    from selenium.webdriver.support.ui import WebDriverWait

    monkeypatch.setenv("DASH_PROPS_CHECK", str(check_props).lower())
    monkeypatch.setenv("DASH_SERVE_DEV_BUNDLES", str(check_props).lower())
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%renderer%}",
        """<script>
        window.calls = [];
        window.dashAntdFunctions = {
            verifyPhoto(file) { window.calls.push('verify:' + file.name); return true; },
            savePhoto({file, onSuccess}) { window.calls.push('save:' + file.name); onSuccess({}); }
        };
        </script>{%renderer%}""",
    )
    app.layout = html.Div(
        [
            dac.ImgCrop(
                dac.Upload(
                    "Choose",
                    id="photo",
                    accept="image/png",
                    showUploadList=False,
                    beforeUpload={"function": "verifyPhoto"},
                    customRequest={"function": "savePhoto"},
                ),
                id="crop",
                modalOk="Confirm",
                modalCancel="Cancel",
            ),
            html.Div(id="result"),
        ]
    )
    app.clientside_callback(
        """(ok, cancel, file) => [ok || 0, cancel || 0, file?.status || 'idle'].join(':')""",
        Output("result", "children"),
        Input("crop", "n_modal_ok"),
        Input("crop", "n_modal_cancel"),
        Input("photo", "changedFile"),
    )
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 10)
    assert (
        driver.execute_script("return JSON.parse(document.querySelector('#_dash-config').textContent).props_check") == check_props
    )
    png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
    sample = tmp_path / "sample.png"
    sample.write_bytes(base64.b64decode(png))

    def choose():
        picker = dash_duo.wait_for_element("input[type=file]")
        assert picker.get_attribute("accept") == "image/png"
        picker.send_keys(str(sample))
        wait.until(lambda d: d.execute_script("return document.querySelector('.ant-modal img')?.naturalWidth > 0"))

    # Activate the actual buttons by keyboard while the modal is animating.
    choose()
    dash_duo.wait_for_element(".ant-modal-footer button").send_keys(Keys.ENTER)
    dash_duo.wait_for_text_to_equal("#result", "0:1:idle")
    wait.until(ec.invisibility_of_element_located(("css selector", ".ant-modal")))
    assert driver.execute_script("return window.calls") == []
    choose()
    dash_duo.wait_for_element(".ant-modal-footer .ant-btn-primary").send_keys(Keys.ENTER)
    dash_duo.wait_for_text_to_equal("#result", "1:1:done")
    assert driver.execute_script("return window.calls") == ["verify:sample.png", "save:sample.png"]
    assert not dash_duo.get_logs()


def test_upload_completion_includes_thumbnail(dash_duo, tmp_path):
    app = Dash(__name__)

    @app.server.post("/upload")
    def upload():
        return {"ok": True}

    app.layout = html.Div([
        dac.Upload("Upload", id="upload", action="/upload", listType="picture-card", showUploadList=False),
        html.Div(id="preview"),
    ])
    app.clientside_callback(
        """(file, files) => {
            if (file?.status !== 'done') return dash_clientside.no_update;
            window.completions = (window.completions || 0) + 1;
            return file.thumbUrl === files[0].thumbUrl ? window.completions + ':' + file.thumbUrl : 'mismatch';
        }""",
        Output("preview", "children"),
        Input("upload", "changedFile"),
        State("upload", "fileList"),
    )
    start_react19_app(dash_duo, app)
    png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
    sample = tmp_path / "sample.png"
    sample.write_bytes(base64.b64decode(png))
    dash_duo.wait_for_element("input[type=file]").send_keys(str(sample))
    dash_duo.wait_for_text_to_equal("#preview", "1:data:image/png;base64," + png)
    assert not dash_duo.get_logs()


def test_upload_clear_cancels_pending_thumbnail(dash_duo, tmp_path):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)

    @app.server.post("/upload")
    def upload():
        return {"ok": True}

    app.layout = html.Div(
        [dac.Upload("Upload", id="upload", action="/upload", listType="picture", showUploadList=False), html.Div(id="files")]
    )

    @app.callback(Output("files", "children"), Input("upload", "fileList"))
    def files(value):
        return ",".join(item["status"] for item in value or []) or "empty"

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_text_to_equal("#files", "empty")
    driver.execute_script("""
        window.FileReader = class extends EventTarget {
            readAsDataURL() { window.pendingReader = this; }
            abort() { this.aborted = true; this.dispatchEvent(new Event('abort')); }
        };
    """)
    sample = tmp_path / "sample.txt"
    sample.write_text("test")
    driver.find_element("css selector", "input[type=file]").send_keys(str(sample))
    dash_duo.wait_for_text_to_equal("#files", "done")
    driver.execute_script("dash_clientside.set_props('upload', {fileList:[]})")
    dash_duo.wait_for_text_to_equal("#files", "empty")
    WebDriverWait(driver, 5).until(lambda d: d.execute_script("return window.pendingReader?.aborted"))
    assert not dash_duo.get_logs()


def test_react19_subscription_updates(dash_duo):
    app = Dash(__name__)
    requests = []

    @app.server.post("/stream")
    def stream():
        requests.append(True)
        return "data: abcdef\n\n", {"Content-Type": "text/event-stream"}

    app.layout = html.Div(
        [
            dac.Command(id="commands", shortcut="ctrl+k", items=[{"key": "a", "label": "Alpha"}]),
            dac.EventSource(id="feed", url="/stream", method="POST"),
            html.Div(id="received"),
        ]
    )

    @app.callback(Output("received", "children"), Input("feed", "streamData"))
    def received(data):
        return data or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_text_to_equal("#received", "abcdef")
    driver.execute_script("window.dash_clientside.set_props('feed', {streamDataMaxLength: 3})")
    dash_duo.wait_for_text_to_equal("#received", "def")
    assert len(requests) == 1

    dash_duo.wait_for_element("#commands input")
    press = "document.dispatchEvent(new KeyboardEvent('keydown', {key:'k', ctrlKey:true, cancelable:true}))"
    driver.execute_script(press)
    dash_duo.wait_for_element('#commands[data-open="true"]')
    driver.execute_script(press)
    assert driver.execute_script("return document.activeElement === document.querySelector('#commands input')")
    assert not dash_duo.get_logs()


@pytest.mark.parametrize("compact", [False, True])
def test_table_and_tree_event_payloads(dash_duo, compact):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Table(
                id="records",
                rowKey="id",
                rowSelection={"type": "checkbox"},
                pagination=False,
                columns=[
                    {"title": "Name", "dataIndex": "name", "sorter": True},
                    {
                        "title": "Status",
                        "dataIndex": "state",
                        "renderType": "badge",
                        "valueEnum": {"ok": {"status": "success", "text": "Ready"}},
                    },
                    {
                        "title": "Group",
                        "dataIndex": "group",
                        "renderType": "tag",
                        "valueEnum": {"a": {"color": "blue", "text": "Group A"}},
                    },
                    {
                        "title": "Action",
                        "key": "actions",
                        "renderType": "actions",
                        "actions": [{"key": "edit", "label": "Edit"}, {"key": "remove", "label": "Delete", "disabled": True}],
                    },
                ],
                dataSource=[{"id": 0, "name": "Alice", "state": "ok", "group": "a"}],
                **({"eventData": {"selectedRows": False, "currentDataSource": False}} if compact else {}),
            ),
            dac.Tree(
                id="choices",
                checkable=True,
                treeData=[{"key": "a", "title": "Alpha"}],
                **({"eventData": {"selectedNodes": False, "checkedNodes": False}} if compact else {}),
            ),
            html.Div(id="result"),
        ]
    )
    app.clientside_callback(
        """function(keys, rows, sorter, data, checked, nodes, selected, items, click) {
            if (!keys?.length || !sorter?.order || !checked?.length || !selected?.length || !click) return '';
            return JSON.stringify([keys, rows?.length ?? null, data?.length ?? null,
                checked, nodes?.length ?? null, selected, items?.length ?? null,
                click.action, click.rowKey, click.timestamp > 0, Object.keys(click).length]);
        }""",
        Output("result", "children"),
        *[Input("records", field) for field in ("selectedRowKeys", "selectedRows", "sorter", "currentDataSource")],
        *[Input("choices", field) for field in ("checkedKeys", "checkedNodes", "selectedKeys", "selectedNodes")],
        Input("records", "rowAction"),
    )
    start_react19_app(dash_duo, app)
    dash_duo.wait_for_text_to_equal(".ant-badge-status-text", "Ready")
    dash_duo.wait_for_text_to_equal(".ant-tag", "Group A")
    dash_duo.find_element(".ant-table-tbody .ant-checkbox-input").click()
    dash_duo.find_element(".ant-table-column-sorters").click()
    dash_duo.find_element(".ant-tree-checkbox").click()
    dash_duo.find_element(".ant-tree-title").click()
    assert not dash_duo.find_elements(".ant-table-tbody button")[1].is_enabled()
    dash_duo.find_element(".ant-table-tbody button").click()
    count = "null" if compact else "1"
    expected = f'[[0],{count},{count},["a"],{count},["a"],{count},"edit",0,true,3]'
    dash_duo.wait_for_text_to_equal("#result", expected)
    assert not dash_duo.get_logs()


def test_plain_table_skips_value_renderers(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Table(
        id="plain",
        columns=[{"title": "Count", "dataIndex": "count", "sorter": {"type": "number"}}],
        dataSource=[{"key": 1, "count": 2}, {"key": 2, "count": 0}],
        pagination=False,
    )
    start_react19_app(dash_duo, app)
    first = ".ant-table-tbody .ant-table-row:first-child td"
    dash_duo.wait_for_text_to_equal(first, "2")
    dash_duo.find_element(".ant-table-column-sorters").click()
    dash_duo.wait_for_text_to_equal(first, "0")
    assert not dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').some(e => e.name.includes('async-table-values'))"
    )
    assert not dash_duo.get_logs()
