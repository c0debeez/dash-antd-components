import { ChildrenProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface AvatarGroupProps extends DataDisplayBaseProps, ChildrenProps {
    /** Set maximum display related configurations */
    max?: { count?: number; style?: Record<string, JSONValue>; popover?: Record<string, JSONValue> };
    /** The shape of the avatar */
    shape?: "circle" | "square";
    /** Component size. */
    size?:
        | number
        | "small"
        | "medium"
        | "default"
        | "large"
        | { xs?: number; sm?: number; md?: number; lg?: number; xl?: number; xxl?: number };
}
