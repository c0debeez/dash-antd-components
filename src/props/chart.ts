import { FunctionProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface ChartPoint {
    /** Horizontal pointer coordinate relative to the chart canvas. */
    x: number;
    /** Vertical pointer coordinate relative to the chart canvas. */
    y: number;
}

export interface ChartEventData {
    /** G2 event name that produced this update. */
    event: string;
    /** JSON-safe datum or list of data associated with the event. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe selection range associated with brush events. */
    selection?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Pointer coordinates when supplied by G2. */
    point?: ChartPoint;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface ChartRelayoutData {
    /** G2 event name that produced this update. */
    event: string;
    /** Current chart container width in CSS pixels. */
    width: number;
    /** Current chart container height in CSS pixels. */
    height: number;
    /** Whether the chart is currently configured to fit its container. */
    responsive: boolean;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface ChartProps extends DashBaseProps {
    /**
     * G2 v5 declarative chart specification. Nested function-valued G2 options may use FunctionProps objects. When theme is omitted, the chart follows the system color scheme with G2 classic and classicDark themes.
     */
    figure: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * JSON-safe global G2 chart options merged before figure. The wrapper owns container, canvas, renderer, plugins, lib, and createCanvas.
     */
    config?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * Whether the chart follows its container size. True forces autoFit, false disables it, and auto respects explicit G2 options before inferring responsiveness. Defaults to auto.
     */
    responsive?: boolean | "auto";
    /** Data from the latest G2 element click event. Clicking the empty plot area clears it. Read-only. */
    clickData?: ChartEventData | null;
    /** Data from the latest G2 element hover event. Read-only. */
    hoverData?: ChartEventData | null;
    /** Whether to clear hoverData when the pointer leaves an element. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Data from the latest enabled G2 element or brush selection interaction. Read-only. */
    selectedData?: ChartEventData | null;
    /** Container dimensions from the latest G2 afterchangesize event. Read-only. */
    relayoutData?: ChartRelayoutData | null;
}
