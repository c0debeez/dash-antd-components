import { FunctionProps } from "props/shared/common";
import { DashBaseProps } from "props/shared/dash";

export interface G2Point {
    /** Horizontal pointer coordinate relative to the chart canvas. */
    x: number;
    /** Vertical pointer coordinate relative to the chart canvas. */
    y: number;
}

export interface G2EventData {
    /** G2 event name that produced this update. */
    event: string;
    /** JSON-safe datum or list of data associated with the event. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe selection range associated with brush events. */
    selection?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Pointer coordinates when supplied by G2. */
    point?: G2Point;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface G2RelayoutData {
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

export interface G2ImageExportConfig {
    /** Accessible label and tooltip for the download button. Defaults according to the ConfigProvider locale. */
    label?: string;
    /** Browser image format. Defaults to png. */
    format?: "png" | "jpeg" | "webp";
    /** Download filename without an extension. The matching extension is appended automatically. Defaults to g2-chart. */
    filename?: string;
    /** Encoding quality from 0 to 1 for JPEG and WebP. Ignored for PNG. Defaults to 0.92. */
    quality?: number;
    /** Output scale relative to the rendered canvas. Defaults to 1. */
    pixelRatio?: number;
}

export interface G2Props extends DashBaseProps {
    /**
     * G2 v5 declarative chart specification. Set the root type to auto to load the AVA extension on demand and generate a recommended chart. Nested function-valued G2 options may use FunctionProps objects.
     */
    options?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * JSON-safe global G2 chart configuration merged before options. The wrapper owns container, canvas, renderer, plugins, lib, and createCanvas.
     */
    config?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * Whether the chart follows its container size. True forces autoFit, false disables it, and auto respects explicit G2 options before inferring responsiveness. Defaults to auto.
     */
    responsive?: boolean | "auto";
    /** Data from the latest G2 element click event. Clicking the empty plot area clears it. Read-only. */
    clickData?: G2EventData | null;
    /** Data from the latest G2 element hover event. Read-only. */
    hoverData?: G2EventData | null;
    /** Whether to clear hoverData when the pointer leaves an element. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Data from the latest enabled G2 element or brush selection interaction. Read-only. */
    selectedData?: G2EventData | null;
    /** Container dimensions from the latest G2 afterchangesize event. Read-only. */
    relayoutData?: G2RelayoutData | null;
    /** Show a built-in image download button. True uses localized PNG defaults; an object configures label, format, filename, quality, and pixelRatio. */
    export?: boolean | G2ImageExportConfig;
}
