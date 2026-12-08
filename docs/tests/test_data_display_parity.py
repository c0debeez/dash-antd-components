from importlib import import_module
from pathlib import Path
from shutil import copyfile

import pytest
from dash import Dash, dcc, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.config import ASSETS_PATH

import dash_antd_components as dac


def demo_for(page, demo_id):
    module = import_module(f"src.layouts.data_display.{page}.layout")
    return next(demo for demo in module.DEMOS if demo.id == demo_id)


SCENARIOS = [
    ("avatar", "avatar-max-count"),
    ("badge", "badge-dynamic"),
    ("calendar", "calendar-lunar"),
    ("calendar", "calendar-select"),
    ("collapse", "collapse-panel-icons"),
    ("image", "image-placeholder"),
    ("image", "image-toolbar"),
    ("image", "image-preview-content"),
    ("image", "image-nested"),
    ("image", "image-preview-wheel"),
    ("listy", "listy-horizontal"),
    ("listy", "listy-scroll-to"),
    ("popover", "popover-shift"),
    ("qr_code", "qr-code-download"),
    ("statistic", "statistic-timer"),
    ("table", "table-expand-all"),
    ("tag", "tag-dynamic"),
    ("tag", "tag-animation"),
    ("tag", "tag-draggable"),
    ("tooltip", "tooltip-shift"),
    ("tooltip", "tooltip-force-align"),
    ("tour", "tour-actions"),
    ("tree", "tree-scroll-to-nested"),
]


@pytest.mark.parametrize(("page", "demo_id"), SCENARIOS)
def test_parity_card_is_mounted_and_source_is_valid(page, demo_id):
    app = Dash(__name__, suppress_callback_exceptions=True)
    demo = demo_for(page, demo_id)
    markdown = ASSETS_PATH.parent / "resources/markdown/data-display" / f"{page.replace('_', '-')}.md"
    assert f"<!-- demo:{demo_id} -->" in markdown.read_text(encoding="utf-8")
    assert demo.layout_for("zh-cn").to_plotly_json()
    assert demo.layout_for("en-us").to_plotly_json()
    namespace = {"app": app, "dac": dac, "html": html, "dcc": dcc}
    exec(compile(demo.python_source_for("en-us"), demo_id, "exec"), namespace)  # noqa: S102 - repository-owned demos.
    if '"function":' in demo.python_source:
        assert "dacfuncs." in demo.javascript_source


def start(dash_duo, tmp_path: Path, *scenarios):
    app = Dash(__name__, assets_folder=str(tmp_path), suppress_callback_exceptions=True)
    app.layout = html.Div(
        [html.Div(demo_for(page, demo_id).layout(), id=f"test-{demo_id}") for page, demo_id in scenarios],
        style={"width": "min(680px, 95vw)", "padding": 24},
    )
    callbacks = {page for page, _ in scenarios}
    for page in callbacks:
        import_module(f"src.callbacks.data_display.{page}").register_callbacks(app)
    scripts = []
    for page, demo_id in scenarios:
        assets = {
            "image-toolbar": ("images/ant-design-logo.svg", "images/panda.svg"),
            "image-preview-content": ("media/flower.mp4",),
        }
        for asset in assets.get(demo_id, ()):
            destination = tmp_path / asset
            destination.parent.mkdir(parents=True, exist_ok=True)
            copyfile(ASSETS_PATH / asset, destination)
        source = demo_for(page, demo_id).javascript_source
        if "window.dashAntdFunctions" in source or demo_id == "tag-draggable":
            scripts.append(source)
    (tmp_path / "parity-demo-functions.js").write_text("\n".join(scripts), encoding="utf-8")
    dash_duo.start_server(app)
    return WebDriverWait(dash_duo.driver, 8)


def test_badge_random_count_and_dot_remain_independent(dash_duo, tmp_path, monkeypatch):
    monkeypatch.setattr("src.callbacks.data_display.badge.randbelow", lambda _: 37)
    wait = start(dash_duo, tmp_path, ("badge", "badge-dynamic"))
    count = "#test-badge-dynamic .ant-badge-count"
    dash_duo.wait_for_element("#badge-random").click()
    wait.until(lambda driver: driver.find_element(By.CSS_SELECTOR, count).get_attribute("title") == "37")
    dash_duo.find_element("#badge-increase").click()
    wait.until(lambda driver: driver.find_element(By.CSS_SELECTOR, count).get_attribute("title") == "38")
    dash_duo.find_element("#badge-dot-switch").click()
    wait.until(lambda driver: not driver.find_elements(By.CSS_SELECTOR, "#test-badge-dynamic .ant-badge-dot"))
    assert dash_duo.find_element(count).get_attribute("title") == "38"
    dash_duo.find_element("#badge-decrease").click()
    wait.until(lambda driver: driver.find_element(By.CSS_SELECTOR, count).get_attribute("title") == "37")
    assert not dash_duo.get_logs()


def test_tree_expands_ancestors_and_scrolls_to_deep_node(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("tree", "tree-scroll-to-nested"))
    button = dash_duo.wait_for_element("#tree-scroll-nested-button")
    holder = "#test-tree-scroll-to-nested .ant-tree-list-holder"
    dash_duo.wait_for_element(holder)
    button.click()
    visible = """
        const holder = document.querySelector(arguments[0]);
        const leaf = [...holder.querySelectorAll(".ant-tree-title")].find(n => n.textContent === "0-3-3-3-3");
        if (!leaf || holder.scrollTop <= 0) return false;
        const viewport = holder.getBoundingClientRect(), target = leaf.getBoundingClientRect();
        return target.top >= viewport.top - 1 && target.bottom <= viewport.bottom + 1;
    """
    wait.until(lambda driver: driver.execute_script(visible, holder))
    dash_duo.driver.execute_script("document.querySelector(arguments[0]).scrollTop = 0", holder)
    wait.until(lambda driver: not driver.execute_script(visible, holder))
    button.click()
    wait.until(lambda driver: driver.execute_script(visible, holder))
    assert not dash_duo.get_logs()


def test_tooltip_realigns_after_async_layout_change(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("tooltip", "tooltip-force-align"))
    trigger = dash_duo.wait_for_element("#tooltip-align-trigger")
    dash_duo.wait_for_element(".tooltip-align-preview")
    initial_y = trigger.rect["y"]
    dash_duo.find_element("#tooltip-align-load").click()
    wait.until(lambda driver: trigger.rect["y"] > initial_y + 60)

    def aligned(driver):
        popup = driver.find_element(By.CSS_SELECTOR, ".tooltip-align-preview").rect
        anchor = trigger.rect
        return abs(popup["y"] + popup["height"] - anchor["y"]) <= 14

    wait.until(aligned)
    assert not dash_duo.get_logs()


def test_table_expands_only_expandable_rows_on_current_page(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("table", "table-expand-all"))
    table = "#test-table-expand-all"
    expand = table + " thead button"
    expanded = table + " tr.ant-table-expanded-row"

    def visible_rows(driver):
        return sum(row.is_displayed() for row in driver.find_elements(By.CSS_SELECTOR, expanded))

    dash_duo.wait_for_element(expand).click()
    wait.until(lambda driver: visible_rows(driver) == 2)
    dash_duo.find_element(table + " .ant-pagination-item-2").click()
    wait.until(lambda driver: visible_rows(driver) == 0)
    dash_duo.find_element(expand).click()
    wait.until(lambda driver: visible_rows(driver) == 1)
    dash_duo.find_element(table + " .ant-pagination-item-1").click()
    wait.until(lambda driver: visible_rows(driver) == 2)
    dash_duo.find_element(expand).click()
    wait.until(lambda driver: visible_rows(driver) == 0)
    assert not dash_duo.get_logs()


def test_tag_add_edit_remove_and_animation(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("tag", "tag-dynamic"), ("tag", "tag-animation"))
    editor = dash_duo.wait_for_element("#tag-editor-input")
    editor.send_keys("New tag")
    dash_duo.find_element("#tag-editor-save").click()
    dash_duo.wait_for_contains_text("#tag-editor-tags", "New tag")
    dash_duo.find_element("#tag-editor-select").click()
    dash_duo.wait_for_element(".ant-select-item-option[title='New tag']").click()
    wait.until(lambda driver: editor.get_attribute("value") == "New tag")
    editor.clear()
    editor.send_keys("Edited tag")
    dash_duo.find_element("#tag-editor-save").click()
    wait.until(lambda driver: "Edited tag" in driver.find_element(By.ID, "tag-editor-tags").text)
    tag = next(
        tag for tag in dash_duo.driver.find_elements(By.CSS_SELECTOR, "#tag-editor-tags .ant-tag") if "Edited tag" in tag.text
    )
    tag.find_element(By.CSS_SELECTOR, ".ant-tag-close-icon").click()
    wait.until(lambda driver: "Edited tag" not in driver.find_element(By.ID, "tag-editor-tags").text)

    dash_duo.find_element("#tag-animation-add").click()
    dash_duo.wait_for_contains_text("#tag-animation-tags", "Tag 1")
    dash_duo.find_element("#tag-animation-remove").click()
    wait.until(lambda driver: not driver.find_elements(By.ID, "tag-animation-item-1"))
    assert not dash_duo.get_logs()


@pytest.mark.parametrize(("name", "prefix"), [("popover", "ant-popover"), ("tooltip", "ant-tooltip")])
def test_open_overlay_flips_within_scroll_viewport(dash_duo, tmp_path, name, prefix):
    wait = start(dash_duo, tmp_path, (name, f"{name}-shift"))
    viewport = f"#{name}-shift-viewport"
    popup = f"{viewport} .{prefix}"
    dash_duo.wait_for_element(popup)
    wait.until(lambda driver: "placement-top" in driver.find_element(By.CSS_SELECTOR, popup).get_attribute("class"))
    dash_duo.driver.execute_script("document.querySelector(arguments[0]).scrollTop = 135", viewport)
    wait.until(lambda driver: "placement-bottom" in driver.find_element(By.CSS_SELECTOR, popup).get_attribute("class"))
    assert not dash_duo.get_logs()


def test_image_progress_and_custom_toolbar_download(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("image", "image-placeholder"), ("image", "image-toolbar"))
    dash_duo.wait_for_element("#image-generate-button").click()
    wait.until(lambda driver: driver.find_element(By.ID, "image-generate-button").get_attribute("disabled"))
    dash_duo.wait_for_element("#image-generate-progress[aria-valuenow='100']")
    dash_duo.wait_for_element("#image-generate-result img")
    dash_duo.wait_for_element("#test-image-toolbar .ant-image").click()
    link = dash_duo.wait_for_element("a[download='ant-design-logo.svg']")
    assert link.get_attribute("download") == "ant-design-logo.svg"
    link.click()
    download = Path(dash_duo.download_path) / "ant-design-logo.svg"
    wait.until(lambda _: download.is_file())
    assert b"<svg" in download.read_bytes()
    assert not dash_duo.get_logs()


def test_qr_code_downloads_are_rendered_in_both_formats(dash_duo, tmp_path):
    wait = start(dash_duo, tmp_path, ("qr_code", "qr-code-download"))
    for extension, selector, signature in [
        ("png", "#qr-code-download-button", b"\x89PNG"),
        ("svg", "#qr-code-download-svg-button", b"<svg"),
    ]:
        dash_duo.wait_for_element(selector).click()
        download = Path(dash_duo.download_path) / f"qr-code.{extension}"
        wait.until(lambda _, download=download: download.is_file())
        assert signature in download.read_bytes()
    assert not dash_duo.get_logs()
