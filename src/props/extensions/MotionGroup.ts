import { ElementMotion } from "./Motion";

export interface MotionGroupProps extends ElementMotion {
    /** Stable unique identifiers in child order. Required for dynamic lists. */
    itemKeys?: Array<string | number>;
    /** Delay between items in milliseconds. Defaults to 60. */
    stagger?: number;
    /** Sequence order. Defaults to forward. */
    staggerDirection?: "forward" | "reverse" | "center";
    /** Animate movement of retained items on list changes. */
    layout?: boolean;
}
