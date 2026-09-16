import { DashBaseProps } from "props/shared/dash";

export interface G6NodeData {
    /** Unique node identifier. */
    id: string;
    /** Application data used by labels, tooltips, and Function Props. */
    data?: Record<string, unknown>;
    /** G6 node style, including coordinates and labelText. */
    style?: Record<string, unknown>;
    /** Parent combo identifier. */
    combo?: string;
    /** Child node identifiers for tree layouts. */
    children?: string[];
    /** Initial element states. */
    states?: string[];
    /** Registered G6 node type. */
    type?: string;
}

export interface G6EdgeData {
    /** Unique edge identifier. G6 generates one when omitted. */
    id?: string;
    /** Source node identifier. */
    source: string;
    /** Target node identifier. */
    target: string;
    /** Application data. */
    data?: Record<string, unknown>;
    /** G6 edge style. */
    style?: Record<string, unknown>;
    /** Initial element states. */
    states?: string[];
    /** Registered G6 edge type. */
    type?: string;
}

export interface G6Data {
    /** Nodes with unique identifiers. */
    nodes?: G6NodeData[];
    /** Edges connecting existing nodes. */
    edges?: G6EdgeData[];
    /** G6 combo objects with id, optional combo parent, data, style, and states. */
    combos?: Array<Record<string, unknown>>;
}

export interface G6EventData {
    /** G6 event name. */
    event: string;
    /** Element category. */
    elementType: "node" | "edge" | "combo";
    /** Element identifier. */
    id: string;
    /** JSON-safe element data. */
    data: Record<string, unknown>;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface G6Props extends DashBaseProps {
    /** G6 v5 nodes, edges, and combos. Updating data rerenders the existing graph. */
    data?: G6Data;
    /** JSON-safe G6 Graph options: layout, node, edge, combo, behaviors, plugins, transforms, and viewport. theme defaults to light/dark following ConfigProvider; explicitly set light, dark, false, a registered theme name, or a FunctionProps reference receiving the previous theme. Explicit styles override theme defaults. Nested function-valued options accept registered FunctionProps references. The wrapper owns container, canvas, renderer, and data. */
    options?: Record<string, unknown>;
    /** Resize the graph to its container. Defaults to true; style.height defaults to 450 pixels. */
    responsive?: boolean;
    /** Latest node, edge, or combo click. Clicking the empty canvas clears it. Read-only. */
    clickData?: G6EventData | null;
    /** Latest node, edge, or combo hover. Read-only. */
    hoverData?: G6EventData | null;
    /** Clear hoverData when leaving an element. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Nodes, edges, and combos in the selected state after enabled selection behaviors run. Read-only. */
    selectedData?: G6Data | null;
    /** Graph data containing the latest positions after layout or element dragging completes. Read-only. */
    relayoutData?: G6Data | null;
}
