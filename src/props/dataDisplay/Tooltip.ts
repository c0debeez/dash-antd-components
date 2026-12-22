import React from "react";
import { ChildrenProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps, Placement } from "./common";

export interface TooltipBaseProps extends DataDisplayBaseProps, ChildrenProps, OpenStateProps, SemanticDOMProps {
    /** Popup alignment options */
    align?: Record<string, JSONValue>;
    /** Whether to show an arrow, or point it at the target center */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Automatically adjust placement when the popup overflows */
    autoAdjustOverflow?: boolean;
    /** The background color. After using this attribute, the internal text color will adapt automatically */
    color?: string;
    /** Whether the popup is open initially */
    defaultOpen?: boolean;
    /** Unmount popup content when hidden */
    destroyOnHidden?: boolean;
    /** Keep popup content updated while hidden */
    fresh?: boolean;
    /** Named function returning the popup container */
    getPopupContainer?: FunctionProps;
    /** Delay in seconds before opening on mouse enter */
    mouseEnterDelay?: number;
    /** Delay in seconds before closing on mouse leave */
    mouseLeaveDelay?: number;
    /** Popup or overlay placement. */
    placement?: Placement;
    /** Actions that open the popup: hover, focus, click or contextMenu */
    trigger?: "hover" | "focus" | "click" | "contextMenu" | Array<"hover" | "focus" | "click" | "contextMenu">;
    /** Popup stacking order */
    zIndex?: number;
}

export interface TooltipProps extends TooltipBaseProps {
    /** Realign the open tooltip after rendering whenever this request number changes. */
    forceAlign?: number;
    /** Title content. */
    title?: React.ReactNode;
}
