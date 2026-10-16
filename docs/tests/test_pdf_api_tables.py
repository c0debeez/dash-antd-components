"""PDF references share the DAC API table's overflow tooltip renderer."""

import pytest
from dash import Dash, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.config import ASSETS_PATH
from src.layouts.extensions.pdf.api import component_api_markdown
from src.layouts.extensions.pdf.primitives import COMPONENTS
from src.utils.renderer import pdf_api_blocks, render_document_page


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("component", ["PDF", *COMPONENTS])
def test_pdf_api_tables_preserve_rows_and_share_overflow_tooltips(component, locale):
    markdown = component_api_markdown(locale, component)
    blocks = pdf_api_blocks(component, locale, "pdf-api-markdown")
    tables = [block for block in blocks if block.__class__.__name__ == "Table"]
    expected_properties = [line.split("`", 2)[1] for line in markdown.splitlines() if line.startswith("| `")]
    assert tables
    assert [row["property"] for table in tables for row in table.dataSource] == expected_properties
    for table in tables:
        assert table.tableLayout == "fixed"
        assert table.pagination is False
        assert [column["dataIndex"] for column in table.columns] == ["property", "description", "type", "default"]
        assert all(column["ellipsis"] == {"showTitle": False} for column in table.columns)
        assert all(column["render"] == {"function": "docs.apiTableCell"} for column in table.columns)
        assert all(r"\|" not in row["type"] for row in table.dataSource)
        assert all(row["description"] for row in table.dataSource)
    assert "pdf-api-markdown" == blocks[0].className


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_pdf_document_route_uses_tables_instead_of_markdown_tables(locale):
    page = render_document_page("pdf-api-pdf", lambda path: path, locale)
    tables = [block for block in page.children if block.__class__.__name__ == "Table"]
    assert len(tables) == 3
    assert len({table.id["index"] for table in tables}) == 3
    assert all("| --- |" not in block.children for block in page.children if block.__class__.__name__ == "Markdown")


def test_pdf_api_overflow_cells_show_full_text_tooltips(dash_duo):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div(
        [
            html.Div("Outside", id="pdf-tooltip-outside"),
            *pdf_api_blocks("PDF", "en-us", "pdf-api-markdown"),
        ]
    )
    dash_duo.start_server(app)
    cell = WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: next(
            (
                item
                for item in driver.find_elements(By.CSS_SELECTOR, ".usage-api-table-cell")
                if driver.execute_script("return arguments[0].scrollWidth > arguments[0].clientWidth + 1", item)
            ),
            False,
        )
    )
    assert dash_duo.driver.execute_script(
        "const style = getComputedStyle(arguments[0]); return [style.whiteSpace, style.textOverflow]", cell
    ) == ["nowrap", "ellipsis"]
    full_text = cell.text
    ActionChains(dash_duo.driver).move_to_element(cell).perform()
    tooltip = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container") if item.is_displayed()), False
        )
    )
    assert tooltip.text == full_text
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#pdf-tooltip-outside")).perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: not any(item.is_displayed() for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container"))
    )
    assert dash_duo.get_logs() == []
