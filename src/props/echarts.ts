import { FunctionProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface EChartsPoint {
    /** Horizontal pointer coordinate relative to the chart canvas. */
    x: number;
    /** Vertical pointer coordinate relative to the chart canvas. */
    y: number;
}

export interface EChartsEventData {
    /** ECharts event name that produced this update. */
    event: string;
    /** ECharts component type associated with the event. */
    componentType?: string;
    /** ECharts series type associated with the event. */
    seriesType?: string;
    /** Zero-based series index. */
    seriesIndex?: number;
    /** Series name. */
    seriesName?: string;
    /** Data item name. */
    name?: string;
    /** Zero-based index of the data item. */
    dataIndex?: number;
    /** JSON-safe source data item. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe encoded value. */
    value?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Pointer coordinates when supplied by ECharts. */
    point?: EChartsPoint;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface EChartsSelectionData {
    /** ECharts selection event name. */
    event: string;
    /** JSON-safe selection payload supplied by ECharts. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface EChartsRelayoutData {
    /** ECharts event name that produced this update. */
    event: string;
    /** JSON-safe zoom, roam, or resize payload. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current chart container width in CSS pixels. */
    width?: number;
    /** Current chart container height in CSS pixels. */
    height?: number;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface EChartsProps extends DashBaseProps {
    /**
     * Declarative Apache ECharts options. Nested function-valued options may use FunctionProps objects.
     */
    options: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * ECharts initialization configuration. Supports theme, renderer, devicePixelRatio, locale, useDirtyRect, and ssr. Set theme to auto to follow the current Ant Design ConfigProvider theme. Defaults to auto.
     */
    config?: Record<string, any | FunctionProps>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether to resize the chart with its container. Defaults to true. */
    responsive?: boolean;
    /** Data from the latest ECharts series click event. Clicking the empty plot area clears it. Read-only. */
    clickData?: EChartsEventData | null;
    /** Data from the latest ECharts series hover event. Read-only. */
    hoverData?: EChartsEventData | null;
    /** Whether to clear hoverData when the pointer leaves a chart element. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Data from the latest ECharts brushselected or selectchanged event. Read-only. */
    selectedData?: EChartsSelectionData | null;
    /** Data from the latest ECharts datazoom, georoam, graphroam, or resize event. Read-only. */
    relayoutData?: EChartsRelayoutData | null;
}
