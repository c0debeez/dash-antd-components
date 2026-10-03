import React from "react";
import type { FunctionProps } from "props/shared/common";
import type { DashBaseProps } from "props/shared/dash";
import type { DashEventData } from "props/shared/events";

export interface SheetCustomTreeNode {
    field: string;
    title?: string;
    collapsed?: boolean;
    description?: string;
    children?: SheetCustomTreeNode[];
}

export interface SheetFields {
    rows?: Array<string | SheetCustomTreeNode>;
    columns?: Array<string | SheetCustomTreeNode>;
    values?: string[];
    valueInCols?: boolean;
    customValueOrder?: number | null;
    /** Strategy-sheet extension tree configuration. */
    customTreeItems?: Array<Record<string, any>>; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface SheetDataConfig {
    /** Row, column, and value field assignments. */
    fields: SheetFields;
    /** Flat JSON-safe business records. */
    data: Array<Record<string, any>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Field metadata such as names and formatters. */
    meta?: Array<Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Initial sort parameters. */
    sortParams?: Array<Record<string, any>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Initial filter parameters. */
    filterParams?: Array<Record<string, any>>; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface SheetOptions {
    width?: number;
    height?: number;
    debug?: boolean;
    hierarchyType?: "grid" | "tree" | "grid-tree";
    interaction?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    style?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    conditions?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    tooltip?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    totals?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    pagination?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    seriesNumber?: { enable?: boolean; text?: string };
    frozen?: {
        rowHeader?: boolean | number;
        rowCount?: number;
        trailingRowCount?: number;
        colCount?: number;
        trailingColCount?: number;
    };
    cornerText?: string;
    cornerExtraFieldText?: string;
    placeholder?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    device?: "pc" | "mobile";
    showDefaultHeaderActionIcon?: boolean;
    headerActionIcons?: Array<Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    customSVGIcons?: Array<Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    dataCell?: FunctionProps;
    cornerCell?: FunctionProps;
    seriesNumberCell?: FunctionProps;
    rowCell?: FunctionProps;
    colCell?: FunctionProps;
    mergedCell?: FunctionProps;
    frame?: FunctionProps;
}

export interface SheetCellData {
    cellType: string;
    rowIndex?: number;
    colIndex?: number;
    field?: string;
    value?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    label?: string;
    rowQuery?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    colQuery?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    isTotals?: boolean;
}

export interface SheetEventDetail {
    /** Cell associated with a pointer event. */
    cell?: SheetCellData;
    /** Selected cells associated with a selection event. */
    cells?: SheetCellData[];
    /** JSON-safe sort or filter operation payload. */
    operation?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Total records before payload truncation. */
    count?: number;
    /** Whether records were omitted from the payload. */
    truncated?: boolean;
    /** Named interaction requested by custom S2 content, such as a tooltip action. */
    action?: string;
}

export interface SheetEventData extends DashEventData {
    source: "s2";
    detail?: SheetEventDetail;
}

export interface SheetSelectionState {
    cells: SheetCellData[];
    count: number;
    truncated: boolean;
    timestamp: number;
}

export interface SheetOperationState {
    value?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    timestamp: number;
}

export interface SheetProps extends DashBaseProps {
    /** Toolbar content rendered above the sheet. SheetExport receives the current table instance automatically. */
    children?: React.ReactNode;
    /** AntV S2 data configuration containing fields, data, metadata, sorting, and filtering. */
    dataCfg: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe AntV S2 sheet options. Nested callbacks may use named FunctionProps references. */
    options?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** S2 event names to observe, or per-event throttle, debounce, and maxItems delivery settings. */
    events?: string[] | Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Latest subscribed event in the shared visualization event envelope. Read-only. */
    eventData?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current bounded cell selection. Read-only. */
    selectionState?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current sort operation state. Read-only. */
    sortState?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current filter operation state. Read-only. */
    filterState?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Resize the sheet with a container. True adapts width only; an object controls each dimension. */
    adaptive?: boolean | { width?: boolean; height?: boolean; getContainer?: FunctionProps };
    /** Whether to display a loading overlay above the sheet. Defaults to false. */
    loading?: boolean;
    /** Sheet implementation. Grid analysis renders structured multi-value cells; strategy supports KPI cells and mini charts. Defaults to pivot. */
    sheetType?: "pivot" | "table" | "gridAnalysis" | "strategy";
    /** JSON-safe S2 theme configuration. Omitted name or name="default" follows ConfigProvider tokens. */
    themeCfg?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Brand color used to generate an S2 theme palette. Explicit palette values take priority. */
    themeColor?: string | null;
}
