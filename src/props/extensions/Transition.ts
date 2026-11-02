import React from "react";
import { DashBaseProps } from "props/shared/dash";

/** Presence, collapse and explicit client-side view transitions. */
export interface TransitionProps extends DashBaseProps {
    /** Content, or controls that trigger a client-side view update. */
    children?: React.ReactNode;
    /** Animation lifecycle. Defaults to presence. View mode requires the runTransition client-side helper. */
    mode?: "presence" | "collapse" | "view";
    /** Presence: fade, slide or scale. View: fade or circular. Collapse: omit this property. */
    effect?: "fade" | "slide" | "scale" | "circular";
    /** Show content in presence/collapse mode. Defaults to true. Not used in view mode. */
    visible?: boolean;
    /** Animation duration in milliseconds. Defaults to 300. */
    duration?: number;
    /** CSS easing function. Defaults to ease-in-out. */
    easing?: string;
    /** Animate initial visible content. Defaults to false. */
    appear?: boolean;
    /** Remove children after exit. Defaults to false; removed Dash callback targets must be handled by the application. */
    unmountOnExit?: boolean;
    /** Disable animation when the user prefers reduced motion. Defaults to true. */
    respectReducedMotion?: boolean;
    /** Current lifecycle state. Read-only. */
    status?: "idle" | "entering" | "exiting" | "running" | "finished" | "error";
    /** Number of completed, non-cancelled transitions. Read-only. */
    n_complete?: number;
    /** Latest configuration or animation error. Read-only. */
    error?: string | null;
}
