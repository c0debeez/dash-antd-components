import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps, Placement } from "./common";

export interface TooltipBaseProps extends DataDisplayBaseProps, OpenStateProps, SemanticDOMProps {
    /** Ant Design align configuration. */
    align?: Record<string, JSONValue>;
    /** Ant Design arrow configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Ant Design autoAdjustOverflow configuration. */
    autoAdjustOverflow?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design defaultOpen configuration. */
    defaultOpen?: boolean;
    /** Ant Design destroyOnHidden configuration. */
    destroyOnHidden?: boolean;
    /** Ant Design fresh configuration. */
    fresh?: boolean;
    /** Ant Design getPopupContainer configuration. */
    getPopupContainer?: FunctionProps;
    /** Ant Design mouseEnterDelay configuration. */
    mouseEnterDelay?: number;
    /** Ant Design mouseLeaveDelay configuration. */
    mouseLeaveDelay?: number;
    /** Popup or overlay placement. */
    placement?: Placement;
    /** Ant Design trigger configuration. */
    trigger?: "hover" | "focus" | "click" | "contextMenu" | Array<"hover" | "focus" | "click" | "contextMenu">;
    /** Ant Design zIndex configuration. */
    zIndex?: number;
}

export interface TooltipProps extends TooltipBaseProps {
    /** Title content. */
    title?: React.ReactNode;
}
