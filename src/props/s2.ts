import { DashBaseProps } from "props/dash";

export interface S2CellInteractionData {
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
}

export interface S2Props extends DashBaseProps {
    /**
     * AntV S2 data configuration. It contains fields, data, and optional meta, sortParams, and filterParams; nested callbacks support named FunctionProps references.
     */
    dataCfg: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * AntV S2 sheet options. Nested callbacks support named FunctionProps references; width and height are managed from the Dash component container. Custom callbacks receive DataCell, Line, and Rect constructors, the current Ant Design token, and the resolved theme name in the function context.
     */
    options?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Sheet implementation used to render the data. Strategy mode supports hierarchical KPI cells and built-in mini charts. Defaults to pivot. */
    sheetType?: "pivot" | "table" | "strategy";
    /**
     * JSON-safe S2 theme configuration. When name is omitted, the theme follows ConfigProvider light or dark mode.
     */
    themeCfg?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Number of cell click interactions. Read-only. */
    n_cell_click?: number;
    /** Compact, JSON-safe business data from the latest cell click. Internal layout metadata is omitted. Read-only. */
    cellClickData?: S2CellInteractionData;
    /** Number of cell double-click interactions. Read-only. */
    n_cell_double_click?: number;
    /** Compact, JSON-safe business data from the latest cell double-click. Internal layout metadata is omitted. Read-only. */
    cellDoubleClickData?: S2CellInteractionData;
    /** Number of selection changes. Read-only. */
    n_selection?: number;
    /** Compact, JSON-safe business data for the latest selected cells. Read-only. */
    selectionData?: S2CellInteractionData[];
    /** Number of sort interactions. Read-only. */
    n_sort?: number;
    /** JSON-safe payload from the latest sort interaction. Read-only. */
    sortData?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Number of filter interactions. Read-only. */
    n_filter?: number;
    /** JSON-safe payload from the latest filter interaction. Read-only. */
    filterData?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Number of completed renders. Read-only. */
    n_rendered?: number;
    /** Number of rendering errors. Read-only. */
    n_error?: number;
    /** JSON-safe payload from the latest rendering error. Read-only. */
    errorData?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}
