import inspect
import re
from pathlib import Path

from dash import html

import dash_antd_components as dac
from docs.examples.data_display.table import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]


def test_table_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "table-basic",
        "table-row-selection",
        "table-selection-actions",
        "table-custom-selection",
        "table-filter-sorter",
        "table-tree-filter",
        "table-filter-search",
        "table-multiple-sorter",
        "table-controlled-filter-sorter",
        "table-custom-filter-dropdown",
        "table-remote-data",
        "table-size",
        "table-bordered",
        "table-expand",
        "table-special-column-order",
        "table-merged-cells",
        "table-tree",
        "table-fixed-header",
        "table-auto-height",
        "table-fixed-columns",
        "table-stacked-fixed-columns",
        "table-fixed-header-columns",
        "table-hidden-columns",
        "table-grouping-columns",
        "table-editable-cell",
        "table-editable-row",
        "table-nested",
        "table-drag-sort",
        "table-column-drag-sort",
        "table-drag-handle",
        "table-ellipsis",
        "table-column-config",
        "table-custom-ellipsis",
        "table-custom-empty",
        "table-summary",
        "table-virtual",
        "table-responsive",
        "table-pagination",
        "table-sticky",
        "table-dynamic-settings",
        "table-style-class",
        "table-dash-state",
    ]
    wide_ids = {
        "table-fixed-header",
        "table-auto-height",
        "table-fixed-columns",
        "table-stacked-fixed-columns",
        "table-fixed-header-columns",
        "table-drag-sort",
        "table-column-drag-sort",
        "table-drag-handle",
        "table-virtual",
        "table-sticky",
    }
    assert all(demo.wide for demo in DEMOS if demo.id in wide_ids)


def test_table_examples_use_supported_components_and_callbacks():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    summary = by_id["table-summary"].layout().summary
    assert isinstance(summary, dac.TableSummary)
    assert isinstance(summary.children, dac.TableSummaryRow)
    assert isinstance(summary.children.children[0], dac.TableSummaryCell)
    assert isinstance(by_id["table-bordered"].layout().title, html.Strong)

    selection_callback = by_id["table-row-selection"].python_callback
    assert 'Input("table-selection", "selectedRowKeys")' in selection_callback
    assert 'Input("table-selection", "selectedRows")' in selection_callback

    state_callback = by_id["table-dash-state"].python_callback
    assert 'Input("table-state", "paginationInfo")' in state_callback
    assert 'Input("table-state", "filters")' in state_callback
    assert 'Input("table-state", "sorter")' in state_callback
    assert by_id["table-dash-state"].source == "dash"

    for demo_id in ("table-drag-sort", "table-column-drag-sort", "table-drag-handle"):
        assert by_id[demo_id].source == "dash"
        assert "DragDropProvider" in by_id[demo_id].python_source
        assert "Sortable(" in by_id[demo_id].python_source
        assert "dragEvent" in by_id[demo_id].python_callback
        assert not by_id[demo_id].javascript_source


def test_table_named_functions_and_theme_styles_are_scoped():
    by_id = {demo.id: demo for demo in DEMOS}
    style_source = by_id["table-style-class"].javascript_source

    assert "var(--ant-color-bg-container)" in style_source
    assert "var(--ant-color-border-secondary)" in style_source

    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = set(re.findall(r"dacfuncs\.([A-Za-z_$][\w$]*\.[A-Za-z_$][\w$]*)\s*=", demo.javascript_source))
        assert definitions == references, demo.id

    basic_javascript = by_id["table-basic"].javascript_source
    assert "key: tag" not in basic_javascript


def test_table_markdown_and_fragment_track_current_contract():
    markdown = (ROOT / "docs/data-display/table.md").read_text(encoding="utf-8")
    source = (ROOT / "src/components/fragments/Table.tsx").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.table.block-1 -->" in markdown
    assert "<!-- i18n:document.table.block-2 -->" in markdown
    assert "<!-- api:Table,TableColumn,TableColumnGroup,TableSummary,TableSummaryRow,TableSummaryCell -->" in markdown
    assert '"filterDropdown"' in source
    assert '"filterIcon"' in source
    assert '"sortIcon"' in source
    assert "paginationInfo: sanitizeForDash(paginationInfo)" in source
    assert "selectedRows: sanitizeForDash(rows)" in source
    assert "@dnd-kit" not in source
    assert "dragSort" not in source
    assert "delete expansion.expandedRowRender" in source
    assert "delete expansion.expandIcon" in source
    assert "delete expansion.rowExpandable" in source


def test_table_sorter_accepts_single_and_multiple_sort_results():
    sorter_annotation = str(inspect.signature(dac.Table.__init__).parameters["sorter"].annotation)
    multiple_sorter = [
        {
            "column": {"title": "年龄", "dataIndex": "age", "key": "age", "sorter": {"multiple": 2}},
            "order": "descend",
            "field": "age",
            "columnKey": "age",
        },
        {
            "column": {"title": "住址", "dataIndex": "address", "key": "address", "sorter": {"multiple": 3}},
            "order": "ascend",
            "field": "address",
            "columnKey": "address",
        },
    ]

    assert dac.Table(sorter=multiple_sorter).sorter == multiple_sorter
    assert "Sequence" in sorter_annotation
    assert "TableSorterResult" in sorter_annotation

    proptypes = (ROOT / "dash_antd_components/proptypes.js").read_text(encoding="utf-8")
    sorter_prop = re.search(r"pk\.Table\.propTypes = \{.*?sorter:(.*?),\n currentDataSource", proptypes, re.DOTALL)
    assert sorter_prop
    assert "pt.arrayOf" in sorter_prop.group(1)
