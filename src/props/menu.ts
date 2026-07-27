import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps, DashStyle } from "props/dash";
import type { MenuTheme } from "antd";
import type { FunctionReference } from "props/compound";

import {
    MenuDividerType as AntdMenuDividerType,
    MenuItemGroupType as AntdMenuItemGroupType,
    MenuItemType as AntdMenuItemType,
    SubMenuType as AntdSubMenuType,
} from "antd/es/menu/interface";

export type MenuMode = "horizontal" | "vertical" | "inline";
export type TriggerSubMenuAction = "click" | "hover";
export type BuiltinPlacements = Record<string, unknown>;
export type RenderIconType = React.ReactNode | FunctionReference;
export type MotionProps = Record<string, unknown>;
export type MenuSemanticClassNames = {
    root?: string;
    itemTitle?: string;
    list?: string;
    item?: string;
    itemIcon?: string;
    itemContent?: string;
    popup?: string | { root?: string };
    subMenu?: {
        item?: string;
        itemTitle?: string;
        list?: string;
        itemContent?: string;
        itemIcon?: string;
    };
};
export type MenuSemanticStyles = {
    root?: DashStyle;
    itemTitle?: DashStyle;
    list?: DashStyle;
    item?: DashStyle;
    itemIcon?: DashStyle;
    itemContent?: DashStyle;
    popup?: DashStyle | { root?: DashStyle };
    subMenu?: {
        item?: DashStyle;
        itemTitle?: DashStyle;
        list?: DashStyle;
        itemContent?: DashStyle;
        itemIcon?: DashStyle;
    };
};

export interface MenuItemType extends Omit<AntdMenuItemType, "ref" | "style">, DashBaseProps {
    /** Display the danger style */
    danger?: boolean;
    /** Whether menu item is disabled */
    disabled?: boolean;
    /** The extra of the menu item */
    extra?: React.ReactNode;
    /** The icon of the menu item */
    icon?: React.ReactNode;
    /** Unique ID of the menu item */
    key: React.Key;
    /** Menu label */
    label?: React.ReactNode;
    /** Internal or external URL opened when the item is clicked. Internal URLs use Dash client-side navigation. */
    href?: string;
    /** Link target used when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether an internal href should force a full page refresh. */
    refresh?: boolean;
    /** Set display title for collapsed item */
    title?: string;
    /** Type of the menu item */
    type?: "item";
}

export interface SubMenuType<T extends MenuItemType = MenuItemType>
    extends Omit<AntdSubMenuType, "ref" | "style" | "children" | "onTitleClick" | "popupRender">, DashBaseProps {
    /** Sub-menus or sub-menu items */
    children: ItemType<T>[];
    /** Whether sub-menu is disabled */
    disabled?: boolean;
    /** Icon of sub menu */
    icon?: React.ReactNode;
    /** Unique ID of the sub menu item */
    key: string;
    /** Menu label */
    label?: React.ReactNode;
    /** Sub-menu class name, not working when mode="inline" */
    popupClassName?: string;
    /** Sub-menu offset, not working when mode="inline" */
    popupOffset?: number[];
    /** Sub-menu style, not working when mode="inline" */
    popupStyle?: DashStyle;
    /** Color theme of the SubMenu (inherits from Menu by default) */
    theme?: "dark" | "light";
    /** Named JavaScript function invoked when the submenu title is clicked. */
    onTitleClick?: FunctionReference;
    /** Named JavaScript function used to customize this submenu popup. */
    popupRender?: FunctionReference;
    /** Type of the sub menu */
    type?: "submenu";
}

export interface MenuItemGroupType<T extends MenuItemType = MenuItemType>
    extends Omit<AntdMenuItemGroupType, "ref" | "style" | "children">, DashBaseProps {
    /** Sub-menu items */
    children?: ItemType<T>[];
    /** The title of the group */
    label?: React.ReactNode;
    /** Type of the group */
    type: "group";
}

export interface MenuDividerType extends Omit<AntdMenuDividerType, "ref" | "style">, DashBaseProps {
    /** Whether line is dashed */
    dashed?: boolean;
    /** Type of the divider */
    type: "divider";
}

export type ItemType<T extends MenuItemType = MenuItemType> =
    T | SubMenuType<T> | MenuItemGroupType<T> | MenuDividerType | null;

export interface MenuProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Color theme of the menu */
    theme?: MenuTheme;
    /** Indent (in pixels) of inline menu items on each level */
    inlineIndent?: number;
    /** Menu item content */
    items?: ItemType[];
    /** Whether the menu is disabled */
    disabled?: boolean;
    /** Semantic DOM class names or a named JavaScript function reference. */
    classNames?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles or a named JavaScript function reference. */
    styles?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** direction of menu */
    direction?: "ltr" | "rtl";
    /** Menu display mode (e.g., horizontal, vertical, inline, etc.) */
    mode?: MenuMode;
    /** Whether the menu is collapsed when in inline mode */
    inlineCollapsed?: boolean;
    /** Default open keys for the menu */
    defaultOpenKeys?: string[];
    /** Open keys for the menu (controlled) */
    openKeys?: string[];
    /** Active key in the menu */
    activeKey?: string;
    /** Whether to activate the first item by default */
    defaultActiveFirst?: boolean;
    /** Whether the menu can be selected */
    selectable?: boolean;
    /** Whether the menu supports multiple selections */
    multiple?: boolean;
    /** Default selected keys for the menu */
    defaultSelectedKeys?: string[];
    /** Selected keys for the menu (controlled) */
    selectedKeys?: string[];
    /** Defines the menu motion. Use `defaultMotions` to configure motions for each mode */
    motion?: MotionProps;
    /** Default menu motion for each mode */
    defaultMotions?: { [key in MenuMode | "other"]?: MotionProps };
    /** Delay before opening a submenu */
    subMenuOpenDelay?: number;
    /** Delay before closing a submenu */
    subMenuCloseDelay?: number;
    /** Force rendering of submenus even when they are not opened */
    forceSubMenuRender?: boolean;
    /** Action to trigger submenu opening or closing */
    triggerSubMenuAction?: TriggerSubMenuAction;
    /** Custom placements for the menu items */
    builtinPlacements?: BuiltinPlacements;
    /** Icon displayed for menu items */
    itemIcon?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Icon displayed for expanded submenus */
    expandIcon?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Indicator for overflowed menu items */
    overflowedIndicator?: React.ReactNode;
    /** Whether overflowed menu items are disabled. */
    disabledOverflow?: boolean;
    /** Tooltip configuration for collapsed items. */
    tooltip?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Named JavaScript function invoked when a menu item is clicked. */
    onClick?: FunctionReference;
    /** Named JavaScript function invoked when a menu item is selected. */
    onSelect?: FunctionReference;
    /** Named JavaScript function invoked when a menu item is deselected. */
    onDeselect?: FunctionReference;
    /** Named JavaScript function invoked when submenu open keys change. */
    onOpenChange?: FunctionReference;
    /** Named JavaScript function used to customize submenu popups. */
    popupRender?: FunctionReference;
    /** CSS selector for the submenu popup container. Defaults to document.body. */
    popupContainer?: string;
    /** Number of times the selected keys changed. */
    n_selects?: number;
    /** Number of times the open keys changed. */
    n_open_changes?: number;
    /** Number of times a menu item was clicked. */
    n_clicks?: number;
}
