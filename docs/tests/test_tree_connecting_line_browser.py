"""Exercise icons and switchers in the Tree documentation."""

from pathlib import Path

from dash import Dash
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_display.tree import register_line_callback
from src.layouts.data_display.tree.layout import custom_icon, custom_switcher, directory, show_line


def test_tree_connecting_line_demo_matches_antd_controls(dash_duo):
    app = Dash(__name__)
    app.layout = show_line()
    register_line_callback(app)
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 10)

    def leaf_mode(label):
        dash_duo.find_element(".ant-select").click()
        wait.until(
            lambda driver: driver.find_element(
                "xpath", f'//div[contains(@class,"ant-select-item-option-content") and normalize-space(.)="{label}"]'
            )
        ).click()

    line_tree = ".ant-tree-show-line"
    check_icon = f"{line_tree} .ant-tree-switcher [data-icon='check']"
    dash_duo.wait_for_element(f"{line_tree} .ant-tree-switcher [data-icon='file']")
    titles = [element.text for element in dash_duo.find_elements(".ant-tree-title")]
    assert titles == [
        "parent 1",
        "parent 1-0",
        "leaf",
        "multiple line title\nmultiple line title",
        "leaf",
        "parent 1-1",
        "parent 1-2",
        "parent 2",
    ]
    assert not dash_duo.driver.find_elements("css selector", ".ant-tree [data-icon='carry-out']")

    leaf_mode("False")
    dash_duo.wait_for_element(f"{line_tree} .ant-tree-switcher-leaf-line")
    leaf_mode("Custom icon")
    dash_duo.wait_for_element(check_icon)

    dash_duo.find_element("#tree-line-icon").click()
    dash_duo.wait_for_element(".ant-tree-iconEle [data-icon='carry-out']")
    branch = dash_duo.driver.find_element(
        "xpath", '//span[@class="ant-tree-title" and text()="parent 1-2"]/ancestor::div[contains(@class,"ant-tree-treenode")][1]'
    )
    branch.find_element("css selector", ".ant-tree-switcher").click()
    dash_duo.wait_for_element(".ant-tree-switcher [data-icon='form']")

    dash_duo.find_element("#tree-line-enabled").click()
    wait.until(lambda driver: not driver.find_elements("css selector", line_tree))
    assert not dash_duo.driver.find_elements("css selector", ".ant-tree-switcher [data-icon='check']")
    dash_duo.find_element("#tree-line-enabled").click()
    dash_duo.wait_for_element(check_icon)
    assert dash_duo.get_logs() == []


def test_tree_custom_icon_follows_node_selection(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"))
    app.layout = custom_icon()
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-tree-switcher_open .anticon-down")
    dash_duo.wait_for_element(".ant-tree-iconEle .anticon-smile")
    selected = ".ant-tree-node-selected .ant-tree-iconEle"
    dash_duo.wait_for_element(f"{selected} .anticon-meh")
    frown = dash_duo.wait_for_element(".ant-tree-iconEle .anticon-frown")
    node = frown.find_element("xpath", "./ancestor::span[contains(@class, 'ant-tree-node-content-wrapper')][1]")
    title = node.find_element("css selector", ".ant-tree-title")
    # Both variants use the same icon name in the DOM, but their SVG paths differ.
    outline = frown.find_element("css selector", "path").get_dom_attribute("d")
    title.click()
    filled = dash_duo.wait_for_element(f"{selected} .anticon-frown path").get_dom_attribute("d")
    assert filled != outline
    title.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element("css selector", ".anticon-frown path").get_dom_attribute("d") == outline
    )
    assert dash_duo.get_logs() == []


def test_tree_custom_switcher_rotates_the_same_arrow(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"))
    app.layout = custom_switcher()
    dash_duo.start_server(app)
    opened = ".ant-tree-show-line .ant-tree-switcher_open .anticon-down"
    closed = ".ant-tree-show-line .ant-tree-switcher_close .anticon-down"

    expanded = dash_duo.wait_for_element(opened)
    collapsed = dash_duo.wait_for_element(closed)
    assert "rotate(0deg)" in expanded.get_dom_attribute("style")
    assert "rotate(-90deg)" in collapsed.get_dom_attribute("style")
    assert collapsed.value_of_css_property("transition-duration") == "0.3s"
    assert [node.text for node in dash_duo.find_elements(".ant-tree-title")] == [
        "parent 1",
        "parent 1-0",
        "leaf",
        "leaf",
        "leaf",
        "parent 1-1",
        "parent 1-2",
    ]

    row = collapsed.find_element("xpath", './ancestor::div[contains(@class,"ant-tree-treenode")][1]')
    collapsed.click()
    opened_again = row.find_element("css selector", ".ant-tree-switcher_open .anticon-down")
    assert "rotate(0deg)" in opened_again.get_dom_attribute("style")
    assert dash_duo.get_logs() == []


def test_directory_tree_uses_antd_folder_file_and_drag_icons(dash_duo):
    app = Dash(__name__)
    app.layout = directory()
    dash_duo.start_server(app)
    tree = ".ant-tree-directory"
    folder_open = f"{tree} .ant-tree-iconEle [data-icon='folder-open']"
    files = f"{tree} .ant-tree-iconEle [data-icon='file']"
    handles = f"{tree} .ant-tree-draggable-icon [data-icon='holder']"

    dash_duo.wait_for_element(folder_open)
    assert len(dash_duo.find_elements(folder_open)) == 2
    assert len(dash_duo.find_elements(files)) == 4
    assert len(dash_duo.find_elements(handles)) == 6

    wait = WebDriverWait(dash_duo.driver, 10)
    folder_title = f"{tree} .ant-tree-title"
    dash_duo.find_element(folder_title).click()
    dash_duo.wait_for_element(f"{tree} .ant-tree-iconEle [data-icon='folder']")
    wait.until(lambda driver: len(driver.find_elements("css selector", files)) == 2)
    dash_duo.find_element(folder_title).click()
    wait.until(lambda driver: len(driver.find_elements("css selector", folder_open)) == 2)
    wait.until(lambda driver: len(driver.find_elements("css selector", files)) == 4)
    assert dash_duo.get_logs() == []
