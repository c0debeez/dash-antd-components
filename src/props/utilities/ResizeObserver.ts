import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface ObservedSize {
    /** Width in CSS pixels. */
    width: number;
    /** Height in CSS pixels. */
    height: number;
}

export interface ResizeObserverProps extends DashBaseProps {
    /** Content of the observed wrapper. With target set, rendered without a wrapper. */
    children?: React.ReactNode;
    /** Dash ID of the element to observe, including concrete pattern-matching IDs. */
    target?: string | Record<string, string | number | boolean>;
    /** CSS box to measure. Default: content-box. */
    box?: "content-box" | "border-box";
    /** Pause measurement without removing the children. Default: false. */
    disabled?: boolean;
    /** Wait for this many quiet milliseconds before publishing a resize. Default: 0. */
    debounce?: number;
    /** Minimum milliseconds between updates, with a trailing update. Default: 100. */
    throttle?: number;
    /** Number of decimal places in the measurements (0 to 6). Default: 0. */
    precision?: number;
    /** Latest width in CSS pixels. Read-only. */
    width?: number;
    /** Latest height in CSS pixels. Read-only. */
    height?: number;
    /** Latest CSS pixel measurements. Read-only. */
    size?: ObservedSize;
    /** Number of reported size changes, excluding the initial measurement of each element. Read-only. */
    n_resizes?: number;
}
