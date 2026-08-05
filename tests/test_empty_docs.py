from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from docs import create_app
from docs.examples.data_display.empty import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_empty_markdown_tracks_official_examples():
    markdown = (ROOT / "docs" / "data-display" / "empty.md").read_text(encoding="utf-8")
    expected_ids = [
        "empty-basic",
        "empty-simple",
        "empty-no-description",
        "empty-customize",
        "empty-image-aliases",
        "empty-global-config",
        "empty-style-class",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.empty.block-1 -->" in markdown
    assert "<!-- i18n:document.empty.block-2 -->" in markdown
    assert "<!-- api:Empty -->" in markdown


def test_empty_examples_cover_current_api():
    by_id = {demo.id: demo for demo in DEMOS}

    assert by_id["empty-basic"].python_source == "dac.Empty()"
    assert 'image="simple"' in by_id["empty-simple"].python_source
    assert "description=False" in by_id["empty-no-description"].python_source
    assert "styles={" in by_id["empty-customize"].python_source
    assert 'image="default"' in by_id["empty-image-aliases"].python_source
    assert "renderEmpty=custom_empty" in by_id["empty-global-config"].python_source
    assert 'icon="SmileOutlined"' in by_id["empty-global-config"].python_source
    assert 'Input("empty-global-config-switch", "checked")' in by_id["empty-global-config"].python_callback
    assert "dac.CascaderPanel(" in by_id["empty-global-config"].python_source
    assert "dac.Mentions(" not in by_id["empty-global-config"].python_source
    assert "dac.List(" not in by_id["empty-global-config"].python_source
    assert 'styles={"function": "empty.semanticStyles"}' in by_id["empty-style-class"].python_source


def test_empty_semantic_styles_use_theme_tokens():
    demo = next(demo for demo in DEMOS if demo.id == "empty-style-class")
    javascript = demo.javascript_source

    assert "dacfuncs.empty.semanticStyles" in javascript
    assert "var(--ant-color-primary-bg)" in javascript
    assert "var(--ant-color-primary-border)" in javascript
    assert "var(--ant-color-primary-text)" in javascript


def test_empty_fragment_maps_aliases_slots_and_function_references():
    source = (ROOT / "src" / "components" / "fragments" / "Empty.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in source
    assert 'image === "simple"' in source
    assert "AntdEmpty.PRESENTED_IMAGE_SIMPLE" in source
    assert 'image === "default"' in source
    assert "AntdEmpty.PRESENTED_IMAGE_DEFAULT" in source
    assert "description={renderDashSlot(description)}" in source
    assert "{renderDashSlot(children)}" in source


def test_config_provider_renders_render_empty_dash_components():
    source = (ROOT / "src" / "components" / "fragments" / "ConfigProvider.tsx").read_text(encoding="utf-8")

    assert "normalizeRenderProp" in source
    assert '["props", "renderEmpty"], true' in source


def test_empty_function_references_are_defined_by_their_demo_sources():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for demo in DEMOS for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}

    assert references == {"empty.semanticStyles"}
    assert references <= definitions


def test_empty_global_config_renders_dash_components_and_toggles_without_errors(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/empty")
    demo_selector = '[data-usage-demo-id="empty-global-config"]'
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            driver.execute_script(
                "const demo = document.querySelector(arguments[0]);"
                "return demo ? [...demo.querySelectorAll('*')].filter("
                "node => node.textContent.trim() === 'Data Not Found'"
                ").length : 0;",
                demo_selector,
            )
            >= 6
        )
    )
    assert not dash_duo.driver.find_elements(
        By.XPATH,
        (f"//*[@data-usage-demo-id='empty-global-config']//*[normalize-space()='Mentions']"),
    )

    dash_duo.find_element("#empty-global-config-switch").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            not driver.execute_script(
                "const demo = document.querySelector(arguments[0]);"
                "return demo && [...demo.querySelectorAll('*')].some("
                "node => node.textContent.trim() === 'Data Not Found'"
                ");",
                demo_selector,
            )
        )
    )

    logs = dash_duo.get_logs()
    assert not logs, "\n".join(log["message"] for log in logs)
