import { DashBaseProps, PersistenceProps } from "props/shared/dash";

export interface X6Data {
    /** X6 node and edge JSON objects in rendering order. Preferred for persistence and round trips. */
    cells?: Array<Record<string, unknown>>;
    /** Alternative node input. Use either cells or nodes/edges. */
    nodes?: Array<Record<string, unknown>>;
    /** Alternative edge input. */
    edges?: Array<Record<string, unknown>>;
}

export interface X6Plugins {
    /** Selection and rubber-band selection. Defaults to true. */
    selection?: boolean | Record<string, unknown>;
    /** Undo and redo history. Defaults to true. */
    history?: boolean | Record<string, unknown>;
    /** Keyboard shortcuts scoped to this graph. Defaults to true. */
    keyboard?: boolean | Record<string, unknown>;
    /** Alignment guides. Defaults to true. */
    snapline?: boolean | Record<string, unknown>;
    /** Node resizing and rotation. Defaults to false. */
    transform?: boolean | Record<string, unknown>;
    /** Copy, cut, and paste shortcuts. Defaults to false. */
    clipboard?: boolean | Record<string, unknown>;
}

export interface X6EventData {
    /** X6 event name. */
    event: string;
    /** Element identifier. */
    id: string;
    /** Element category. */
    elementType: "node" | "edge";
    /** JSON-safe node or edge data. */
    data: Record<string, unknown>;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface X6Labels {
    /** Undo button label. */
    undo?: string;
    /** Redo button label. */
    redo?: string;
    /** Zoom-in button label. */
    zoomIn?: string;
    /** Zoom-out button label. */
    zoomOut?: string;
    /** Fit-to-view button label. */
    fitView?: string;
    /** Delete-selection button label. */
    remove?: string;
    /** Invalid graph error message. */
    error?: string;
}

export interface X6Props extends DashBaseProps, PersistenceProps {
    /** Controlled X6 data. Accepts cells or nodes/edges; edits publish the native {cells: [...]} representation after each completed model batch. */
    data?: X6Data;
    /** JSON-safe X6 Graph constructor options. Function-valued options use registered FunctionProps. Container, model, view, dimensions, autoResize, and async rendering are owned by the wrapper. Changing options recreates the graph and clears undo history while retaining current data. */
    options?: Record<string, unknown>;
    /** Configure supported X6 plugins using booleans or JSON option objects. Changes recreate the graph. */
    plugins?: X6Plugins;
    /** Allow model edits. False disables editing and edit shortcuts while retaining view navigation. Defaults to true. */
    editable?: boolean;
    /** Show the localized text-button toolbar. Defaults to true. */
    toolbar?: boolean;
    /** Follow container size changes. Defaults to true. */
    responsive?: boolean;
    /** Fit or center content on data replacement and container resize. Defaults to fit; false preserves the viewport. */
    autoFit?: "fit" | "center" | false;
    /** Toolbar and error-label overrides. Chinese locales default to Chinese, other locales to English. Explicit labels have priority. */
    labels?: X6Labels;
    /** Latest node or edge click. Blank canvas clicks clear the value. Read-only. */
    clickData?: X6EventData | null;
    /** Latest node or edge hover. Read-only. */
    hoverData?: X6EventData | null;
    /** Clear hoverData when leaving an element or the canvas. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Currently selected cells as X6 JSON objects. Read-only. */
    selectedData?: X6Data | null;
    /** Current viewport dimensions, zoom and translation after navigation or resize. Read-only. */
    relayoutData?: Record<string, unknown> | null;
}
