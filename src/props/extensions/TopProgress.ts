import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface TopProgressProps extends DashBaseProps {
    /** Content wrapped by the loading indicator. */
    children?: React.ReactNode;
    /** Whether to show the indeterminate progress indicator. Dash loading state also activates the indicator. */
    spinning?: boolean;
    /** Controlled progress between 0 and 1. Values below 1 show the bar and 1 completes it. */
    progress?: number;
    /** Delay in milliseconds before showing a newly activated indicator. */
    delay?: number;
    /** Delay in milliseconds before completing an inactive indicator. */
    finishDelay?: number;
    /** Remove an indicator owned by this component when it unmounts. */
    removeOnUnmount?: boolean;
    /** Minimum progress used when the indicator starts. */
    minimum?: number;
    /** CSS easing used by progress transitions. */
    easing?: string;
    /** Transition duration in milliseconds. */
    speed?: number;
    /** Whether automatic trickle increments are enabled. */
    trickle?: boolean;
    /** Amount added during each automatic trickle step. */
    trickleRate?: number;
    /** Interval in milliseconds between automatic trickle steps. */
    trickleSpeed?: number;
    /** Whether to render the spinner alongside the progress bar. */
    showSpinner?: boolean;
    /** CSS selector of the element that receives the generated progress markup. */
    parent?: string;
    /** Custom progress markup. It must contain elements matching barSelector and, when enabled, spinnerSelector. */
    template?: string;
    /** CSS selector used to locate the bar in the progress template. */
    barSelector?: string;
    /** CSS selector used to locate the spinner in the progress template. */
    spinnerSelector?: string;
    /** Positioning strategy. An empty string lets NProgress detect the best strategy. */
    positionUsing?: "" | "translate3d" | "translate" | "margin";
    /** Color of the progress bar, peg glow, and spinner. Defaults to the theme primary color. */
    color?: string;
    /** Height of the progress bar in pixels. */
    height?: number;
    /** CSS stacking order of the bar and spinner. */
    zIndex?: number;
}
