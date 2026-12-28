import { MotionBase } from "./Motion";

export interface ViewTransitionProps extends MotionBase {
    /** Snapshot animation. Defaults to fade. */
    animation?: "fade" | "circular" | "slide";
    /** Reveal center in viewport pixels. Defaults to the click position or element center. */
    origin?: { x: number; y: number };
    /** Animate the outgoing snapshot instead of the incoming one. */
    reverse?: boolean;
}
