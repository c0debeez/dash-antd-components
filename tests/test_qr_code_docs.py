from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from docs import create_app
from docs.examples.data_display.qr_code import DEMOS, QR_CODE_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_qr_code_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "data-display" / "qr-code.md").read_text(encoding="utf-8")
    expected_ids = [
        "qr-code-basic",
        "qr-code-icon",
        "qr-code-status",
        "qr-code-custom-status",
        "qr-code-type",
        "qr-code-size",
        "qr-code-color",
        "qr-code-download",
        "qr-code-error-level",
        "qr-code-advanced",
        "qr-code-semantic-style",
        "qr-code-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.qr-code.block-1 -->" in markdown
    assert "<!-- i18n:document.qr-code.block-2 -->" in markdown
    assert "<!-- api:QRCode -->" in markdown


def test_qr_code_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    status_source = by_id["qr-code-status"].python_source
    type_source = by_id["qr-code-type"].python_source
    error_source = by_id["qr-code-error-level"].python_source

    for status in ("active", "expired", "loading", "scanned"):
        assert f'status="{status}"' in status_source
    assert 'type="canvas"' in type_source
    assert 'type="svg"' in type_source
    for level in ("L", "M", "Q", "H"):
        assert f'"{level}"' in error_source
    assert "bgColor=" in by_id["qr-code-color"].python_source
    assert "icon=QR_ICON" in by_id["qr-code-icon"].python_source


def test_qr_code_callbacks_and_render_nodes_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}
    size_callback = by_id["qr-code-size"].python_callback
    download_callback = by_id["qr-code-download"].python_callback
    state_callback = by_id["qr-code-dash-state"].python_callback
    status_source = by_id["qr-code-custom-status"].python_source
    semantic_javascript = by_id["qr-code-semantic-style"].javascript_source

    assert 'Output("qr-code-size", "size")' in size_callback
    assert 'Input("qr-code-size-slider", "value")' in size_callback
    assert 'document.querySelector("#qr-code-download canvas")' in download_callback
    assert 'Input("qr-code-state", "n_refreshes")' in state_callback
    assert "statusRender=html.Span(" in status_source
    assert 'className="dac-qr-code-status-refresh"' in status_source
    assert not by_id["qr-code-custom-status"].javascript_source
    assert "dacfuncs.qrCode.semanticClassNames" in semantic_javascript
    assert "dacfuncs.qrCode.semanticStyles" in semantic_javascript
    assert "statusRender" not in semantic_javascript


def test_qr_code_fragment_maps_refresh_to_dash_state():
    source = (ROOT / "src" / "components" / "fragments" / "QRCode.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in source
    assert 'closest?.(".dac-qr-code-status-refresh")' in source
    assert "onClick={handleClick}" in source
    assert "onKeyDown={handleKeyDown}" in source
    assert "onRefresh={refresh}" in source
    assert "data-dash-is-loading={getLoadingState(loading_state) || undefined}" in source


def test_qr_code_function_references_have_focused_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(QR_CODE_JS)}

    assert references == {
        "qrCode.semanticClassNames",
        "qrCode.semanticStyles",
    }
    assert references <= definitions
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert shown == demo_references


def test_qr_code_status_renderer_returns_dash_components_and_refreshes(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/qr-code")
    refresh = WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.find_element(
            By.CSS_SELECTOR,
            "#qr-code-state .dac-qr-code-status-refresh",
        )
    )
    refresh.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: "n_refreshes=1" in driver.find_element(By.ID, "qr-code-state-output").text
    )

    assert dash_duo.get_logs() == []
