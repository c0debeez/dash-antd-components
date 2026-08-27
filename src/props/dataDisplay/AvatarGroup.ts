import { DataDisplayBaseProps, JSONValue } from "./common";

export interface AvatarGroupProps extends DataDisplayBaseProps {
    /** Ant Design max configuration. */
    max?: { count?: number; style?: Record<string, JSONValue>; popover?: Record<string, JSONValue> };
    /** Ant Design shape configuration. */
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
