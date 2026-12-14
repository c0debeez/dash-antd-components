import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface IntersectionObserverProps extends DashBaseProps {
    /** Content of the observed wrapper. With target set, rendered without a wrapper. */
    children?: React.ReactNode;
    /** Dash ID of the observed element, including concrete pattern-matching IDs. */
    target?: string | Record<string, string | number | boolean>;
    /** Dash ID of the scroll container. If omitted, observe against the viewport. */
    root?: string | Record<string, string | number | boolean>;
    /** CSS pixel or percentage margins around the observation root. Default: 0px. */
    rootMargin?: string;
    /** Intersection ratios between zero and one. The smallest ratio defines entry into view. Default: 0. */
    threshold?: number | number[];
    /** Stop observing the target as soon as it is in view. Default: false. */
    once?: boolean;
    /** Pause observation without removing the children. Default: false. */
    disabled?: boolean;
    /** Whether the target is intersecting at or above the minimum threshold. Read-only. */
    inView?: boolean;
    /** Visible proportion of the target, sampled at the observation thresholds. Read-only. */
    intersectionRatio?: number;
    /** Number of transitions into view after the first measurement. Read-only. */
    n_enters?: number;
    /** Number of transitions out of view after the first measurement. Read-only. */
    n_leaves?: number;
}
