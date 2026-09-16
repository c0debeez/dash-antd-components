import { DashBaseProps } from "props/shared/dash";
import type { FunctionProps } from "props/shared/common";
import React from "react";

export interface S2CellInteractionData {
    /** S2 event name that produced this update. */
    event: string;
    /** S2 cell category, such as dataCell, rowCell, or colCell. */
    cellType: string;
    /** Zero-based row index when available. */
    rowIndex?: number;
    /** Zero-based column index when available. */
    colIndex?: number;
    /** Data field represented by the cell. */
    field?: string;
    /** Raw value represented by the cell. */
    value?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Formatted text displayed by the cell. */
    label?: string;
    /** Row dimensions that identify the cell. */
    rowQuery?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Column dimensions that identify the cell. */
    colQuery?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether the cell represents a subtotal or total. */
    isTotals?: boolean;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface S2SelectionData {
    /** Compact data for selected cells, capped to keep Dash payloads bounded. */
    cells: Array<Omit<S2CellInteractionData, "event" | "timestamp">>;
    /** Total number of selected cells before capping. */
    count: number;
    /** Whether cells were omitted from the payload. */
    truncated: boolean;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface S2OperationData {
    /** JSON-safe S2 sort or filter parameters. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface S2Props extends DashBaseProps {
    /** Toolbar content rendered above the sheet. S2Export components receive the current table instance automatically. */
    children?: React.ReactNode;
    /**
     * AntV S2 data configuration. It contains fields, data, and optional meta, sortParams, and filterParams; nested callbacks support named FunctionProps references.
     */
    dataCfg: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * AntV S2 sheet options. Nested callbacks support named FunctionProps references. Width and height provide fixed dimensions and fall back to the component container size; adaptive can override either dimension. Custom callbacks receive DataCell, Line, and Rect constructors, the current Ant Design token, and the resolved theme name in the function context.
     */
    options?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * Resize the sheet with a container. True adapts width only; an object controls width and height independently and may provide a named getContainer function. False or omitted disables resize observation.
     */
    adaptive?:
        | boolean
        | {
              /** Whether the sheet width follows the adaptive container. Defaults to true. */
              width?: boolean;
              /** Whether the sheet height follows the adaptive container. Defaults to true. */
              height?: boolean;
              /** Named clientside function that returns the element to observe. Defaults to the S2 sheet container. */
              getContainer?: FunctionProps;
          };
    /** Whether to display a loading overlay above the sheet. Defaults to false. */
    loading?: boolean;
    /** Sheet implementation used to render the data. Strategy mode supports hierarchical KPI cells and built-in mini charts. Defaults to pivot. */
    sheetType?: "pivot" | "table" | "strategy";
    /**
     * JSON-safe S2 theme configuration. When name is omitted, the theme follows ConfigProvider light or dark mode.
     */
    themeCfg?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Brand color used to generate a complete palette from the selected S2 theme. Explicit themeCfg.palette values take priority. */
    themeColor?: string | null;
    /** Compact business data from the latest cell click. Repeated clicks are distinguished by timestamp. Read-only. */
    clickData?: S2CellInteractionData | null;
    /** Compact business data from the latest cell double-click. Read-only. */
    doubleClickData?: S2CellInteractionData | null;
    /** Compact business data from the latest hovered cell. Read-only. */
    hoverData?: S2CellInteractionData | null;
    /** Whether to clear hoverData when the pointer leaves the sheet. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Bounded data from the current cell selection. At most 500 cells are included; reset interactions set it to null. Read-only. */
    selectedData?: S2SelectionData | null;
    /** Parameters from the latest sort interaction. Read-only. */
    sortData?: S2OperationData | null;
    /** Parameters from the latest filter interaction. Read-only. */
    filterData?: S2OperationData | null;
}
