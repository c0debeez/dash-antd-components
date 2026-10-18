import React from "react";
import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface TableSorterResult {
    /** Sorted column definition. */
    column?: Record<string, JSONValue>;
    /** Active sort direction. */
    order?: "ascend" | "descend" | null;
    /** Data field used for sorting. */
    field?: Key | Key[];
    /** Stable key of the sorted column. */
    columnKey?: Key;
}

export interface TableExpandableConfig {
    /** Initially expanded row keys. */
    defaultExpandedRowKeys?: Key[];
    /** Named function used to render expanded row content. */
    expandedRowRender?: FunctionProps;
    /** Render expanded content before the row is first expanded. Default: false */
    forceRender?: boolean;
    /** Expand-column title. */
    columnTitle?: DashNode;
    /** Expand a row when it is clicked. */
    expandRowByClick?: boolean;
    /** Named function used to render the expand icon. */
    expandIcon?: FunctionProps;
    /** Expand every row initially. */
    defaultExpandAllRows?: boolean;
    /** Tree indentation in pixels. */
    indentSize?: number;
    /** Whether the expand column is shown. */
    showExpandColumn?: boolean;
    /** Expanded-row class name or named function. */
    expandedRowClassName?: string | FunctionProps;
    /** Field containing nested rows. */
    childrenColumnName?: string;
    /** Named predicate that determines whether a row can expand. */
    rowExpandable?: FunctionProps;
    /** Expand-column width. */
    columnWidth?: string | number;
    /** Fix the expand column. */
    fixed?: boolean | "left" | "right";
    /** Offset applied to expanded row content. */
    expandedRowOffset?: number;
}

export interface TableProps extends Omit<DataDisplayBaseProps, "children">, PersistenceProps, SemanticDOMProps {
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Table column definitions. Set `searchable: true` for a built-in search filter dropdown or `editable: true` for immediate inline editing. Use `editable: {saveOnBlur: true, requiredMessage: "..."}` to edit on click, save on blur/Enter, and reject an empty value. Flat columns with plain Sortable titles automatically publish reordered columns on drop; no sorting callback is needed. Custom components, virtual tables, grouped headers and titles with callback IDs or custom handles/feedback retain their own sorting behavior. */
    columns?: JSONValue[];
    /** Default configuration applied to every column. */
    column?: Record<string, JSONValue>;
    /** Ant Design components configuration. */
    components?: Record<string, JSONValue>;
    /** Table row records. Cell values may be JSON data or Dash components, including callback-enabled controls. */
    dataSource?: Array<Record<string, JSONValue | DashNode>>;
    /** Ant Design expandable configuration. */
    expandable?: TableExpandableConfig;
    /** Fixed footer content or a named render function reference. */
    footer?: DashNode | FunctionProps;
    /** Named function that returns the popup container for table overlays. */
    getPopupContainer?: FunctionProps;
    /** Whether to show a loading state. */
    loading?: boolean | Record<string, JSONValue>;
    /** Locale overrides. `emptyText` accepts text or a Dash component. */
    locale?: Record<string, JSONValue | DashNode>;
    /** Ant Design pagination configuration. */
    pagination?: boolean | Record<string, JSONValue>;
    /** Ant Design rowClassName configuration. */
    rowClassName?: string | FunctionProps;
    /** Ant Design rowKey configuration. */
    rowKey?: string | FunctionProps;
    /** Whether table rows highlight on hover. */
    rowHoverable?: boolean;
    /** Row selection configuration. Custom selections accept `preset: "all" | "invert" | "none" | "odd" | "even"`. Changes publish selectedRowKeys and selectedRows. */
    rowSelection?: Record<string, JSONValue>;
    /** Ant Design scroll configuration. */
    scroll?: Record<string, JSONValue>;
    /** Scroll to a row index, row key, or vertical pixel offset. */
    scrollTo?: { index?: number; key?: Key; top?: number };
    /** Ant Design showHeader configuration. */
    showHeader?: boolean;
    /** Ant Design showSorterTooltip configuration. */
    showSorterTooltip?: boolean | Record<string, JSONValue>;
    /** Table summary content rendered inside the Ant Design summary context. */
    summary?: React.ReactNode;
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Ant Design sortDirections configuration. */
    sortDirections?: Array<"ascend" | "descend">;
    /** Ant Design sticky configuration. */
    sticky?: boolean | Record<string, JSONValue>;
    /** Ant Design tableLayout configuration. */
    tableLayout?: "auto" | "fixed";
    /** Fixed title content or a named render function reference. */
    title?: DashNode | FunctionProps;
    /** Ant Design virtual configuration. */
    virtual?: boolean;
    /** Ant Design paginationInfo configuration. */
    paginationInfo?: Record<string, JSONValue>;
    /** Ant Design filters configuration. */
    filters?: Record<string, JSONValue>;
    /** Current sorter result. Multiple-column sorting returns an array. */
    sorter?: TableSorterResult | TableSorterResult[];
    /** Ant Design currentDataSource configuration. */
    currentDataSource?: Array<Record<string, JSONValue>>;
    /** Ant Design selectedRowKeys configuration. */
    selectedRowKeys?: Key[];
    /** Ant Design selectedRows configuration. */
    selectedRows?: Array<Record<string, JSONValue>>;
    /** Ant Design expandedRowKeys configuration. */
    expandedRowKeys?: Key[];
}
