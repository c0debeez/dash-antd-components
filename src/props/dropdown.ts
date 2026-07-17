import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";
import { DropdownProps as AntdDropdownProps } from "antd";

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
    arrow?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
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
    menu?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM class names. */
    classNames?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles. */
    styles?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether the dropdown menu is currently open. */
    open?: boolean;
    /** Number of times the dropdown open state changed. */
    n_open_changes?: number;
    /** Set the align type of the dropdown. */
    align?: Omit<AntdDropdownProps["align"], "_experimental">;
    /** Set the transition name of the dropdown. */
    transitionName?: string;
    /** Placement of popup menu. */
    placement?:
        | "topLeft"
        | "topCenter"
        | "topRight"
        | "bottomLeft"
        | "bottomCenter"
        | "bottomRight"
        | "top"
        | "bottom"
        | "left"
        | "leftTop"
        | "leftBottom"
        | "right"
        | "rightTop"
        | "rightBottom";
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
    /** Number of times a menu item was selected. */
    n_selects?: number;
}
