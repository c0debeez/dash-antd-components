from __future__ import annotations

from dash import Dash, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from docs.examples.data_display import tree
from docs.examples.data_entry import cascader, tree_select


def test_tree_async_loading_uses_dash_callback(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(tree.async_load())
    tree._register_async_callback(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-tree-switcher", timeout=30).click()
    dash_duo.wait_for_text_to_equal(
        "#tree-async-output",
        "已加载节点 0，累计加载 1 次",
        timeout=30,
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-tree-treenode")) >= 5)


def test_tree_select_async_loading_uses_dash_callback(dash_duo):
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = html.Div(tree_select.async_load())
    tree_select.register_callbacks(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#tree-select-async", timeout=30).click()
    dash_duo.wait_for_element(".ant-select-tree-switcher", timeout=30).click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-treenode")) >= 5
    )


def test_cascader_async_loading_uses_dash_callback(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(cascader.lazy_load())
    cascader._register_lazy_callback(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#cascader-lazy", timeout=30).click()
    dash_duo.wait_for_element(".ant-cascader-menu-item", timeout=30).click()
    dash_duo.wait_for_text_to_equal(
        "#cascader-lazy-output",
        "已加载 浙江，累计加载 1 次",
        timeout=30,
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menu")) == 2)
