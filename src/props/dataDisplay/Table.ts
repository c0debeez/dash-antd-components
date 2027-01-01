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
    columnTitle?: DashNode | FunctionProps;
    /** Show an expand-all control for expandable rows on the current page. */
    showExpandAll?: boolean;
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

export interface TableProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Set a field to false to omit its full records from future events. Keys and controlled state remain available. Both fields default to true. */
    eventData?: { selectedRows?: boolean; currentDataSource?: boolean };
    /** Latest actions-column click. Requires a stable string or numeric row key. */
    rowAction?: { action: string; rowKey: Key; timestamp: number };
    /** Whether to show all table borders */
    bordered?: boolean;
    /** Table column definitions. Use `renderType: "badge" | "tag"` with `valueEnum: {active: {text: "Active", status: "success", color: "green"}}`, or `renderType: "actions"` with `actions: [{key: "edit", label: "Edit", danger: false, disabled: false}]` to publish rowAction. A custom render takes precedence. Set `searchable: true` for a built-in search filter dropdown or `editable: true` for immediate inline editing. Use `editable: {saveOnBlur: true, requiredMessage: "..."}` to edit on click, save on blur/Enter, and reject an empty value. Use `ellipsis: {tooltip: true}` (or a Tooltip options object) to show clipped cell text only on overflow. Use `sorter: {type: "string" | "number" | "date"}` for local sorting, optionally with `locale`, `numeric`, `sensitivity`, `nulls` ("first" or "last"), or `multiple`. Flat columns with plain Sortable titles automatically publish reordered columns on drop; no sorting callback is needed. Custom components, virtual tables, grouped headers and titles with callback IDs or custom handles/feedback retain their own sorting behavior. */
    columns?: JSONValue[];
    /** Keys of visible leaf columns in their original order. Null or omitted uses the column defaults; an empty list hides all data columns. Explicitly hidden columns remain hidden and built-in selection and expansion columns are unaffected. */
    visibleColumns?: Key[] | null;
    /** Default configuration applied to every column. */
    column?: Record<string, JSONValue>;
    /** Override default table elements */
    components?: Record<string, JSONValue>;
    /** Table row records. Cell values may be JSON data or Dash components, including callback-enabled controls. */
    dataSource?: Array<Record<string, JSONValue | DashNode>>;
    /** Config expandable content */
    expandable?: TableExpandableConfig;
    /** Fixed footer content or a named render function reference. */
    footer?: DashNode | FunctionProps;
    /** Named function that returns the popup container for table overlays. */
    getPopupContainer?: FunctionProps;
    /** Whether to show a loading state. */
    loading?: boolean | Record<string, JSONValue>;
    /** Locale overrides. `emptyText` accepts text or a Dash component. */
    locale?: Record<string, JSONValue | DashNode>;
    /** Config of pagination. You can ref table pagination config or full pagination document, hide it by setting it to false */
    pagination?: boolean | Record<string, JSONValue>;
    /** Row's className */
    rowClassName?: string | FunctionProps;
    /** Row's unique key, could be a string or function that returns a string */
    rowKey?: string | FunctionProps;
    /** Whether table rows highlight on hover. */
    rowHoverable?: boolean;
    /** Row selection configuration. Custom selections accept `preset: "all" | "invert" | "none" | "odd" | "even"`. Changes publish selectedRowKeys and selectedRows. */
    rowSelection?: Record<string, JSONValue>;
    /** Whether the table can be scrollable, config */
    scroll?: Record<string, JSONValue>;
    /** Scroll to a row index, row key, or vertical pixel offset. */
    scrollTo?: { index?: number; key?: Key; top?: number };
    /** Whether to show table header */
    showHeader?: boolean;
    /** The header show next sorter direction tooltip. It will be set as the property of Tooltip if its type is object */
    showSorterTooltip?: boolean | Record<string, JSONValue>;
    /** Table summary content rendered inside the Ant Design summary context. */
    summary?: React.ReactNode;
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Supported sort way, could be ascend, descend */
    sortDirections?: Array<"ascend" | "descend">;
    /** Set sticky header and scroll bar */
    sticky?: boolean | Record<string, JSONValue>;
    /** The table-layout attribute of table element */
    tableLayout?: "auto" | "fixed";
    /** Fixed title content or a named render function reference. */
    title?: DashNode | FunctionProps;
    /** Support virtual list */
    virtual?: boolean;
    /** Current pagination state reported to Dash */
    paginationInfo?: Record<string, JSONValue>;
    /** Current column filters reported to Dash */
    filters?: Record<string, JSONValue>;
    /** Current sorter result. Multiple-column sorting returns an array. */
    sorter?: TableSorterResult | TableSorterResult[];
    /** Records in the current filtered and sorted table view */
    currentDataSource?: Array<Record<string, JSONValue>>;
    /** Keys of the selected rows */
    selectedRowKeys?: Key[];
    /** Records of the selected rows */
    selectedRows?: Array<Record<string, JSONValue>>;
    /** Keys of the expanded rows */
    expandedRowKeys?: Key[];
    /** State emitted by the most recent expand-all action. Read-only. */
    expandedAll?: boolean;
}
