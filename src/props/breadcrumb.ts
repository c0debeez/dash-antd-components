import React from "react";
import { CommonProps } from "props/common";
import { FunctionReference, JSONValue } from "props/compound";
import { DashBaseProps, DashStyle } from "props/dash";

export type BreadcrumbSemanticDOM = "root" | "item" | "separator";

export interface BreadcrumbClassNameMap {
    /** Root element class name. */
    root?: string;
    /** Breadcrumb item class name. */
    item?: string;
    /** Separator class name. */
    separator?: string;
}

export interface BreadcrumbStyleMap {
    /** Root element inline style. */
    root?: DashStyle;
    /** Breadcrumb item inline style. */
    item?: DashStyle;
    /** Separator inline style. */
    separator?: DashStyle;
}

export type BreadcrumbClassNames = BreadcrumbClassNameMap | FunctionReference;
export type BreadcrumbStyles = BreadcrumbStyleMap | FunctionReference;

export interface BreadcrumbMenuItem {
    /** Unique menu item key. */
    key: string | number;
    /** Menu item label. */
    label?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Menu item icon. */
    icon?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Extra content displayed at the end of the menu item. */
    extra?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Internal or external link opened by the menu item. */
    href?: string;
    /** Link target used when href is specified. */
    target?: "_self" | "_blank" | "_parent" | "_top" | string;
    /** Whether an internal href should force a full page refresh. */
    refresh?: boolean;
    /** Whether the menu item is disabled. */
    disabled?: boolean;
    /** Whether the menu item uses the danger style. */
    danger?: boolean;
    /** Menu item kind. */
    type?: "item" | "submenu" | "group" | "divider";
    /** Nested menu items. */
    children?: BreadcrumbMenuItem[];
}

export interface BreadcrumbItemProps {
    /** The children of the component */
    children?: React.ReactNode;
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** The menu props */
    menu?: BreadcrumbMenu;
    /** The dropdown props */
    dropdownProps?: Record<string, JSONValue>;
    /** Custom separator */
    separator?: React.ReactNode;
}

export interface BreadcrumbMenu {
    /** Menu entries displayed below the breadcrumb item. */
    items?: BreadcrumbMenuItem[];
    /** Whether menu items can be selected. */
    selectable?: boolean;
    /** Selected menu item keys. */
    selectedKeys?: (string | number)[];
    /** Initially selected menu item keys. */
    defaultSelectedKeys?: (string | number)[];
    /** Named function invoked when a menu item is clicked. */
    onClick?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface BreadcrumbItemType {
    /** Unique key of the breadcrumb item. */
    key?: string | number;
    /** Mark the item as a standalone separator. */
    type?: "item" | "separator";
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** Link target used when href is specified. */
    target?: "_self" | "_blank" | "_parent" | "_top" | string;
    /** Whether an internal href should force a full page refresh. */
    refresh?: boolean;
    /** Connected path. Each path will connect with prev one. Can not work with href */
    path?: string;
    /** item name */
    title?: React.ReactNode;
    /** The name of the breadcrumb item */
    breadcrumbName?: string;
    /** The menu props */
    menu?: BreadcrumbMenu;
    /** The dropdown props */
    dropdownProps?: Record<string, JSONValue>;
    /** Custom dropdown arrow icon for this item. */
    dropdownIcon?: React.ReactNode;
    /** Named function invoked when this breadcrumb item is clicked. */
    onClick?: FunctionReference;
    /** Custom separator used when type is separator. */
    separator?: React.ReactNode;
    /** CSS class name of the item. */
    className?: string;
    /** Inline style of the item. */
    style?: DashStyle;
    /** Deprecated nested route definitions used by the legacy routes API. */
    children?: BreadcrumbItemType[];
}

export interface BreadcrumbProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Routing parameters */
    params?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** The routing stack information of router */
    items?: BreadcrumbItemType[];
    /** Deprecated routing stack; use items instead. */
    routes?: BreadcrumbItemType[];
    /** Named function used to render route items. */
    itemRender?: FunctionReference;
    /** Custom separator */
    separator?: React.ReactNode;
    /** Dropdown arrow icon. */
    dropdownIcon?: React.ReactNode;
    /** Semantic DOM class names, supplied as an object or named function reference. */
    classNames?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles, supplied as an object or named function reference. */
    styles?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Last clicked breadcrumb item key. */
    activeKey?: string;
    /** Number of times a breadcrumb item was clicked. */
    n_clicks?: number;
}
