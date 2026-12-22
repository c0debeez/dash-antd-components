import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface NavigationProgressProps extends DashBaseProps {
    /** Content wrapped by the loading indicator. */
    children?: React.ReactNode;
    /** Whether to show the indeterminate progress indicator. Dash loading state also activates the indicator. */
    spinning?: boolean;
    /** Controlled percentage from 0 to 100. At 100 the indicator completes. Takes precedence over commands. */
    progress?: number;
    /** Starting percentage for automatic progress. */
    initialProgress?: number;
    /** One-shot action. Use a new commandId to repeat an action. Value is a percentage or a step (default 1). */
    command?: {
        action: "start" | "stop" | "increment" | "decrement" | "set" | "reset" | "complete";
        value?: number;
        commandId?: string | number;
    };
    /** Mount in the document body or parent selector. Set false to render inside this component. */
    withinPortal?: boolean;
    /** Delay in milliseconds before showing a newly activated indicator. */
    delay?: number;
    /** Delay in milliseconds before completing an inactive indicator. */
    finishDelay?: number;
    /** Remove immediately on unmount. If false, fade out over speed milliseconds before removal. */
    removeOnUnmount?: boolean;
    /** CSS easing used by progress transitions. */
    easing?: string;
    /** Transition duration in milliseconds. */
    speed?: number;
    /** Whether automatic trickle increments are enabled. */
    trickle?: boolean;
    /** Optional fixed percentage points per step. By default steps shrink as progress advances. */
    trickleRate?: number;
    /** Interval in milliseconds between automatic trickle steps. */
    stepInterval?: number;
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
    /** Positioning strategy. Defaults to translate3d. */
    positionUsing?: "" | "translate3d" | "translate" | "margin";
    /** Color of the progress bar and spinner. Defaults to the theme primary color. */
    color?: string;
    /** Height of the progress bar in pixels. Defaults to 2. */
    size?: number;
    /** CSS stacking order of the bar and spinner. */
    zIndex?: number;
}
