import React from "react";
import { CommonProps } from "props/shared/common";
import { FunctionProps } from "props/shared/compound";
import { DashBaseProps, DashStyle } from "props/shared/dash";
import type { DropdownProps as AntdDropdownProps } from "antd";

export interface DropdownMenuItem {
    /** Unique menu item key. */
    key?: string | number;
    /** Menu item label; accepts a Dash component. */
    label?: React.ReactNode;
    /** Menu item icon; accepts a Dash component. */
    icon?: React.ReactNode;
    /** Extra content displayed at the end of the item; accepts a Dash component. */
    extra?: React.ReactNode;
    /** Internal or external URL opened when the item is clicked. */
    href?: string;
    /** Link target used when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether an internal href forces a full-page refresh. */
    refresh?: boolean;
    /** Whether the menu item is disabled. */
    disabled?: boolean;
    /** Whether the menu item uses the danger style. */
    danger?: boolean;
    /** Menu item kind. */
    type?: "item" | "submenu" | "group" | "divider";
    /** Nested menu items. */
    children?: DropdownMenuItem[];
    /** Whether a divider is dashed. */
    dashed?: boolean;
}

export interface DropdownMenu {
    /** CSS class for the menu root. */
    className?: string;
    /** Inline styles for the menu root. */
    style?: DashStyle;
    /** Menu entries. */
    items?: DropdownMenuItem[];
    /** Whether menu items can be selected. */
    selectable?: boolean;
    /** Whether multiple menu items can be selected. */
    multiple?: boolean;
    /** Initially selected menu item keys. */
    defaultSelectedKeys?: string[];
    /** Selected menu item keys. */
    selectedKeys?: string[];
    /** Initially opened submenu keys. */
    defaultOpenKeys?: string[];
    /** Opened submenu keys. */
    openKeys?: string[];
    /** Active menu item key. */
    activeKey?: string;
    /** Menu color theme. */
    theme?: "light" | "dark";
    /** Delay before opening a submenu. */
    subMenuOpenDelay?: number;
    /** Delay before closing a submenu. */
    subMenuCloseDelay?: number;
    /** Whether to render submenu content before it is visible. */
    forceSubMenuRender?: boolean;
    /** Action that opens a submenu. */
    triggerSubMenuAction?: "click" | "hover";
}

export type DropdownSemanticDOM = "root" | "item" | "itemTitle" | "itemIcon" | "itemContent";

export type DropdownClassNames = Partial<Record<DropdownSemanticDOM, string>> | FunctionProps;

export type DropdownStyles = Partial<Record<DropdownSemanticDOM, DashStyle>> | FunctionProps;

export interface PopupRenderProps {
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
        menu?: DashStyle;
        /** content element style */
        content?: DashStyle;
    };
}

export interface DropdownSelectionRect {
    /** Left edge relative to the viewport, in CSS pixels. */
    left: number;
    /** Top edge relative to the viewport, in CSS pixels. */
    top: number;
    /** Selection width in CSS pixels. */
    width: number;
    /** Selection height in CSS pixels. */
    height: number;
}

export interface DropdownProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Whether the dropdown arrow should be visible. */
    arrow?:
        | boolean
        | {
              /** Whether the arrow points at the center of the trigger. */
              pointAtCenter?: boolean;
          };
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
    popupRender?: PopupRenderProps;
    /** How the dropdown opens. Use selection alone to show it next to selected text. Hover requires a pointer. */
    trigger?: ("click" | "hover" | "contextMenu" | "selection")[];
    /** Minimum length of the trimmed selection. Defaults to 1. */
    selectionMinLength?: number;
    /** Extra gap between the selected text and the popup, in CSS pixels. Defaults to 4. */
    selectionOffset?: number;
    /** Whether clicking a menu item clears the browser selection. Defaults to true. */
    clearSelectionOnClick?: boolean;
    /** Last selected text, retained when the popup closes and sent with menu clicks. Read only. */
    selectedText?: string;
    /** Viewport bounds at the time of the last selection. Read only. */
    selectionRect?: DropdownSelectionRect;
    /** Number of valid text selections. Read only. */
    n_selections?: number;
    /** The menu props */
    menu?: DropdownMenu;
    /** Semantic DOM class names, supplied as an object or named function reference. */
    classNames?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles, supplied as an object or named function reference. */
    styles?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether the dropdown menu is currently open. Selection mode also requires a valid selection. */
    open?: boolean;
    /** Source of the most recent dropdown open-state change. */
    openChangeSource?: "trigger" | "menu";
    /** Set the align type of the dropdown. */
    align?: Omit<AntdDropdownProps["align"], "_experimental">;
    /** Set the transition name of the dropdown. */
    transitionName?: string;
    /** Placement of popup menu. */
    placement?:
        | "topLeft"
        | "topRight"
        | "bottomLeft"
        | "bottomRight"
        | "top"
        | "bottom"
        | "left"
        | "leftTop"
        | "leftBottom"
        | "right"
        | "rightTop"
        | "rightBottom";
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
