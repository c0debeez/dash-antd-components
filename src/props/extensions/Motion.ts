import React from "react";
import { DashBaseProps } from "props/shared/dash";

export type MotionPreset =
    | "fade"
    | "fadeUp"
    | "fadeDown"
    | "fadeLeft"
    | "fadeRight"
    | "slideUp"
    | "slideDown"
    | "slideLeft"
    | "slideRight"
    | "scale"
    | "zoomIn"
    | "zoomOut"
    | "collapse"
    | "collapseWidth"
    | "flipX"
    | "flipY"
    | "blur"
    | "none";

export type MotionFrame = {
    /** Opacity from zero to one. */
    opacity?: number;
    /** Horizontal offset in pixels. */
    x?: number;
    /** Vertical offset in pixels. */
    y?: number;
    /** Uniform scale. */
    scale?: number;
    /** Rotation in degrees. */
    rotate?: number;
    /** Blur radius in pixels. */
    blur?: number;
};

export interface MotionBase extends DashBaseProps {
    /** Content to animate. */
    children?: React.ReactNode;
    /** Duration in milliseconds. Defaults to the theme's motion duration. */
    duration?: number;
    /** CSS easing or easeIn, easeOut, easeInOut. */
    easing?: string;
    /** Skip animations without skipping the update. */
    disabled?: boolean;
    /** Respect the user's reduced motion preference. Defaults to true. */
    respectReducedMotion?: boolean;
    /** Read-only animation lifecycle state. */
    status?: "idle" | "entering" | "exiting" | "running" | "finished" | "error";
    /** Number of completed, non-cancelled animations. */
    n_complete?: number;
    /** Latest animation error, if any. */
    error?: string | null;
}

export interface ElementMotion extends MotionBase {
    /** Change this number to replay entry without remounting the content. */
    replay?: number;
    /** Preset for enter and exit. Defaults to fade for Motion, fadeUp for MotionGroup. */
    animation?: MotionPreset;
    /** Override the starting preset or frame for entry. */
    enter?: MotionPreset | MotionFrame;
    /** Override the final preset or frame for exit. */
    exit?: MotionPreset | MotionFrame;
    /** Initial delay in milliseconds. */
    delay?: number;
    /** Animate initially visible content. Defaults to true. */
    appear?: boolean;
}

export interface MotionProps extends ElementMotion {
    /** Show the content. Defaults to true. */
    visible?: boolean;
    /** Initial frame, overriding enter on first appearance. */
    initial?: MotionFrame;
    /** Target frame. Changing it animates to the new values. */
    animate?: MotionFrame;
    /** Additional target properties while hovered. */
    whileHover?: MotionFrame;
    /** Additional target properties while pressed. */
    whileTap?: MotionFrame;
    /** Additional target properties while focus is within the content. */
    whileFocus?: MotionFrame;
    /** Gate visibility by viewport intersection. Defaults to once=true, threshold=0. */
    viewport?: { once?: boolean; threshold?: number };
    /** Keep children mounted when hidden. Defaults to true. */
    keepMounted?: boolean;
}
