import type { FunctionProps } from "props/shared/common";
import type { DashBaseProps } from "props/shared/dash";
import type { DashEventData } from "props/shared/events";

export interface ChartPointer {
    /** Horizontal coordinate relative to the chart canvas. */
    x: number;
    /** Vertical coordinate relative to the chart canvas. */
    y: number;
}

export interface ChartEventDetail {
    /** JSON-safe source datum associated with a mark event. */
    datum?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe data collection associated with a selection event. */
    data?: any[]; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** G2 selection range or interaction metadata. */
    selection?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Pointer coordinates relative to the chart canvas. */
    pointer?: ChartPointer;
    /** Total records before payload truncation. */
    count?: number;
    /** Whether records were omitted from the payload. */
    truncated?: boolean;
}

export interface ChartEventData extends DashEventData {
    source: "g2";
    detail?: ChartEventDetail;
}

export interface ChartSelectionState {
    /** Selection mechanism that produced the current state. */
    mode: "element" | "brush" | "axis";
    /** Selected JSON-safe data records, capped according to the event subscription. */
    data: any[]; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Total selected record count before capping. */
    count: number;
    /** Whether records were omitted from data. */
    truncated: boolean;
    /** G2 selection range or interaction metadata. */
    selection?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface ChartViewState {
    /** Current chart container width in CSS pixels. */
    width: number;
    /** Current chart container height in CSS pixels. */
    height: number;
    /** Whether the chart currently fits its container. */
    autoFit: boolean;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface ChartSpec {
    /** Root mark or composition type. */
    type?: string;
    /** Inline data, a remote data descriptor, or inherited view data. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Visual channel encodings such as x, y, color, size, and shape. */
    encode?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Ordered data and coordinate transforms. */
    transform?: Array<Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Scale definitions keyed by visual channel. */
    scale?: Record<string, Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Coordinate configuration. */
    coordinate?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Axis configuration or false to hide axes. */
    axis?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Legend configuration or false to hide legends. */
    legend?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Tooltip configuration or false to disable tooltips. */
    tooltip?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Interaction definitions or false to disable interactions. */
    interaction?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Mark style channels. */
    style?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Label definitions. */
    labels?: Array<Record<string, any | FunctionProps>>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Animation configuration or false to disable animation. */
    animate?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Theme name or partial theme configuration. */
    theme?: string | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Child specs for views, facets, and layered compositions. */
    children?: ChartSpec[];
    /** Whether marks are clipped to the coordinate bounds. */
    clip?: boolean;
    /** Mark-specific layout configuration, such as Sankey node placement. */
    layout?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Chart title or title configuration. */
    title?: string | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Slider component configuration or false to hide it. */
    slider?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Scrollbar component configuration or false to hide it. */
    scrollbar?: boolean | Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Explicit chart width in CSS pixels. */
    width?: number;
    /** Explicit chart height in CSS pixels. */
    height?: number;
    /** Outer margin in CSS pixels, applied to all sides unless overridden. */
    margin?: number;
    marginTop?: number;
    marginRight?: number;
    marginBottom?: number;
    marginLeft?: number;
    /** Plot padding in CSS pixels, or "auto" to let G2 fit the guides. */
    padding?: number | "auto";
    paddingTop?: number | "auto";
    paddingRight?: number | "auto";
    paddingBottom?: number | "auto";
    paddingLeft?: number | "auto";
    /** Whether G2 automatically fits its container. */
    autoFit?: boolean;
}

export interface ChartImageExportConfig {
    /** Accessible label and tooltip for the download button. Defaults according to the ConfigProvider locale. */
    label?: string;
    /** Browser image format. Defaults to png. */
    format?: "png" | "jpeg" | "webp";
    /** Download filename without an extension. Defaults to chart. */
    filename?: string;
    /** Encoding quality from 0 to 1 for JPEG and WebP. Defaults to 0.92. */
    quality?: number;
    /** Rasterization scale relative to the rendered canvas. Defaults to 1. */
    pixelRatio?: number;
}

export interface ChartExportRequest extends ChartImageExportConfig {
    /** Unique command identifier. Change it to request another download. */
    requestId: string | number;
}

export interface ChartProps extends DashBaseProps {
    /** Complete JSON-safe G2 v5 declarative specification passed to chart.options once per render. */
    options?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** G2 event names to observe, or per-event throttle, debounce, and maxItems delivery settings. */
    events?: string[] | Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Latest subscribed event in the shared visualization event envelope. Read-only. */
    eventData?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current element, brush, or axis selection state. Read-only. */
    selectionState?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current rendered chart size and auto-fit state. Read-only; subscribe to afterchangesize in events. */
    viewState?: Record<string, any> | null; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether the chart follows its container size. True forces autoFit, false disables it, and auto respects options. Defaults to auto. */
    responsive?: boolean | "auto";
    /** Keep built-in tooltips within the viewport or chart, including clipping scroll containers. Defaults to false. Explicit G2 tooltip bounds or mount take precedence. */
    tooltipBoundary?: "viewport" | "container" | false;
    /** Minimum gap, in CSS pixels, between the tooltip and its boundary. Defaults to 8. */
    tooltipPadding?: number;
    /** Show a built-in image download button. True uses localized PNG defaults; an object configures the export. */
    export?: boolean | ChartImageExportConfig;
    /** Download an image without showing the built-in button. Change requestId for each export. Options override export settings. */
    exportRequest?: ChartExportRequest;
}
