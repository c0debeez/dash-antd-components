import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface MenuItem {
    /** The key of the menu item */
    key?: React.Key;
    /** The name of the menu item */
    title?: React.ReactNode;
    /** The label of the menu item */
    label?: React.ReactNode;
    /** The path of the menu item */
    path?: string;
    /** The href of the menu item */
    href?: string;
    /** Link target used when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether an internal href should force a full page refresh. */
    refresh?: boolean;
    /** CSS class name of the item. */
    className?: string;
    /** Inline style of the item. */
    style?: React.CSSProperties;
}

export interface BreadcrumbItemProps {
    /** The children of the component */
    children?: React.ReactNode;
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** The menu props */
    menu?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** The dropdown props */
    dropdownProps?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Custom separator */
    separator?: React.ReactNode;
}

export interface BreadcrumbItemType {
    /** Unique key of the breadcrumb item. */
    key?: React.Key;
    /** Mark the item as a standalone separator. */
    type?: "item" | "separator";
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** Link target used when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether an internal href should force a full page refresh. */
    refresh?: boolean;
    /** Connected path. Each path will connect with prev one. Can not work with href */
    path?: string;
    /** item name */
    title?: React.ReactNode;
    /** The name of the breadcrumb item */
    breadcrumbName?: string;
    /** The menu props */
    menu?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** The dropdown props */
    dropdownProps?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Custom separator used when type is separator. */
    separator?: React.ReactNode;
    /** CSS class name of the item. */
    className?: string;
    /** Inline style of the item. */
    style?: React.CSSProperties;
}

export interface BreadcrumbProps<T extends Record<string, unknown> = Record<string, unknown>>
    extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Routing parameters */
    params?: T;
    /** The routing stack information of router */
    items?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Custom separator */
    separator?: React.ReactNode;
    /** Dropdown arrow icon. */
    dropdownIcon?: React.ReactNode;
    /** Semantic DOM class names. */
    classNames?: Record<string, unknown>;
    /** Semantic DOM styles. */
    styles?: Record<string, React.CSSProperties>;
    /** Last clicked breadcrumb item key. */
    activeKey?: string;
    /** Number of times a breadcrumb item was clicked. */
    n_clicks?: number;
}
