import React from "react";
import { DataDisplayBaseProps } from "./common";

export interface AvatarProps extends DataDisplayBaseProps {
    /** Ant Design alt configuration. */
    alt?: string;
    /** Ant Design crossOrigin configuration. */
    crossOrigin?: "anonymous" | "use-credentials" | "";
    /** Whether the avatar image can be dragged. */
    draggable?: boolean | "true" | "false";
    /** Ant Design gap configuration. */
    gap?: number;
    /** Icon content. */
    icon?: React.ReactNode;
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
    /** Ant Design src configuration. */
    src?: string | React.ReactNode;
    /** Ant Design srcSet configuration. */
    srcSet?: string;
    /** Number of avatar clicks. */
    n_clicks?: number;
    /** Number of times the avatar image failed to load. Read-only. */
    n_error?: number;
}
