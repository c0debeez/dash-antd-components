import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";
import { DropdownArrowOptions } from "antd/es/dropdown/dropdown";
import type { AlignType as RcAlignType } from "@rc-component/trigger";
import { MenuProps } from "props/menu";

export type AlignType = Omit<RcAlignType, "_experimental">;

interface popupRenderProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Semantic DOM class */
    classNames?: {
        /** menu element className */
        menu?: string;
        /** content element className */
        content?: string;
    };
    /** Semantic DOM style */
    styles?: {
        /** menu element style */
        menu?: React.CSSProperties;
        /** content element style */
        content?: React.CSSProperties;
    };
}

export interface DropdownProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Whether the dropdown arrow should be visible. */
    arrow?: boolean | DropdownArrowOptions;
    /** Whether to adjust dropdown placement automatically when dropdown is off-screen */
    autoAdjustOverflow?: boolean;
    /** Focus element in overlay when opened. */
    autoFocus?: boolean;
    /** Get the current active key of the dropdown menu. */
    activeKey?: string;
    /** Whether the dropdown menu is disabled. */
    disabled?: boolean;
    /** Whether to destroy the dropdown menu when hidden */
    destroyOnHidden?: boolean;
    /** Customize the rendering of the dropdown menu */
    popupRender?: popupRenderProps;
    /** The trigger mode which executes the dropdown action. Note that hover can't be used on touchscreens. */
    trigger?: ("click" | "hover" | "contextMenu")[];
    /** The menu props */
    menu?: MenuProps;
    /** Whether the dropdown menu is currently open. */
    open?: boolean;
    /** Set the align type of the dropdown. */
    align?: AlignType;
    /** Set the transition name of the dropdown. */
    transitionName?: string;
    /** Placement of popup menu. */
    placement?: "topLeft" | "topCenter" | "topRight" | "bottomLeft" | "bottomCenter" | "bottomRight" | "top" | "bottom";
    /** The class name of the dropdown root element */
    overlayClassName?: string;
    /** The style of the dropdown root element */
    overlayStyle?: React.CSSProperties;
    /** The popup container which the dropdown menu is rendered to, default to body, use querySelector to pass the selector of the container */
    popupContainer?: string;
    /** Get the current selected key of the dropdown menu. */
    selectedKeys?: string[];
    /** Whether to use the portal to render the dropdown */
    forceRender?: boolean;
    /** Set the mouse enter delay of the dropdown */
    mouseEnterDelay?: number;
    /** Set the mouse leave delay of the dropdown */
    mouseLeaveDelay?: number;
    /** The class name of the dropdown when it is open */
    openClassName?: string;
    /** An integer that represents the number of times that this element has been clicked. */
    n_clicks?: number;
}
