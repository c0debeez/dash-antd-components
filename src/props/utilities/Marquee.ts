import type React from "react";
import type { DashBaseProps, DashStyle } from "props/shared/dash";

interface MarqueeDirection {
    xs?: boolean;
    sm?: boolean;
    md?: boolean;
    lg?: boolean;
    xl?: boolean;
    xxl?: boolean;
    xxxl?: boolean;
}
interface MarqueeGap {
    xs?: number | string;
    sm?: number | string;
    md?: number | string;
    lg?: number | string;
    xl?: number | string;
    xxl?: number | string;
    xxxl?: number | string;
}

export interface MarqueeProps extends DashBaseProps {
    /** Content to display. Use static presentation elements for repeated items. */
    children?: React.ReactNode;
    /** Layout of the moving items. Defaults to default. */
    variant?: "default" | "isometric" | "circle";
    /** Scroll vertically, optionally by Ant Design breakpoint. Ignored for circle. */
    vertical?: boolean | MarqueeDirection;
    /** Reverse the animation. */
    reverse?: boolean;
    /** Seconds per full group or revolution. Defaults to 20. */
    duration?: number;
    /** Item spacing: small, middle (default), large, pixels or CSS length, optionally by breakpoint. */
    gap?: string | number | MarqueeGap;
    /** Minimum number of groups including the original, from 2 to 64. Defaults to 2. */
    repeat?: number;
    /** Fill spare space with visual copies. Defaults to true. */
    autoFill?: boolean;
    /** Pause the loop without resetting its position. */
    paused?: boolean;
    /** Pause while hovering. */
    pauseOnHover?: boolean;
    /** Reveal the original items when navigating with the keyboard. Defaults to true. */
    pauseOnFocus?: boolean;
    /** Pause outside the viewport or on a hidden page. Defaults to true. */
    pauseOnHidden?: boolean;
    /** Respect the system reduced-motion preference. Defaults to true. */
    respectReducedMotion?: boolean;
    /** Fade edges using a linear (true), elliptical or rectangular mask. */
    fadeEdges?: boolean | "linear" | "ellipse" | "rect";
    /** Fade width in pixels or CSS lengths, or [x,y] for rect. Defaults to 10%. */
    fadeEdgesSize?: number | string | (number | string)[];
    /** CSS color painted over the edges instead of fading to transparency. */
    fadeEdgeColor?: string;
    /** Plane or ring inclination in degrees. */
    tilt?: number;
    /** Perspective distance in pixels. Defaults to 1000. */
    perspective?: number;
    /** Isometric plane rotation in degrees. */
    rotate?: number;
    /** Isometric horizontal skew in degrees. */
    skew?: number;
    /** Circle radius in pixels or [horizontal, depth] radii. Defaults to 180. */
    radius?: number | number[];
    /** Inline styles for semantic elements. */
    styles?: { root?: DashStyle; content?: DashStyle; group?: DashStyle; item?: DashStyle; fade?: DashStyle };
    /** CSS classes for semantic elements. */
    classNames?: { root?: string; content?: string; group?: string; item?: string; fade?: string };
}
