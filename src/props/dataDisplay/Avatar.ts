import React from "react";
import { ChildrenProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface AvatarProps extends DataDisplayBaseProps, ChildrenProps {
    /** This attribute defines the alternative text describing the image */
    alt?: string;
    /** CORS settings attributes */
    crossOrigin?: "anonymous" | "use-credentials" | "";
    /** Whether the avatar image can be dragged. */
    draggable?: boolean | "true" | "false";
    /** Letter type unit distance between left and right sides */
    gap?: number;
    /** Icon content. */
    icon?: React.ReactNode;
    /** The shape of avatar */
    shape?: "circle" | "square";
    /** Component size. */
    size?:
        | number
        | "small"
        | "medium"
        | "default"
        | "large"
        | { xs?: number; sm?: number; md?: number; lg?: number; xl?: number; xxl?: number };
    /** The address of the image for an image avatar or image element */
    src?: string | React.ReactNode;
    /** A list of sources to use for different screen resolutions */
    srcSet?: string;
    /** Number of avatar clicks. */
    n_clicks?: number;
    /** Number of times the avatar image failed to load. Read-only. */
    n_error?: number;
}
