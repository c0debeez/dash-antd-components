import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";
import { DropdownProps } from "antd";
import { MenuProps } from "props/menu";
import { AlignType } from "props/dropdown";
import type { AnyObject } from "antd/es/_util/type";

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
}

export interface BreadcrumbItemProps extends DashBaseProps {
    /** The children of the component */
    children?: React.ReactNode;
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** The menu props */
    menu?: Omit<MenuProps, "items"> & { items?: MenuItem[] };
    /** The dropdown props */
    dropdownProps?: DropdownProps;
    /** Custom separator */
    separator?: React.ReactNode;
}

export interface BreadcrumbSeparatorType {
    /** Mark as separator */
    type: "separator";
    /** Custom separator */
    separator?: React.ReactNode;
}

export interface BreadcrumbItemType extends DashBaseProps {
    /** Target of hyperlink. Can not work with path */
    href?: string;
    /** Connected path. Each path will connect with prev one. Can not work with href */
    path?: string;
    /** item name */
    title?: React.ReactNode;
    /** The name of the breadcrumb item */
    breadcrumbName?: string;
    /** The menu props */
    menu?: BreadcrumbItemProps["menu"];
    /** The dropdown props */
    dropdownProps?: Omit<DropdownProps, "menu" | "align"> & { menu?: MenuProps } & { align?: AlignType };
}

export interface BreadcrumbProps<T extends AnyObject = AnyObject> extends DashBaseProps, CommonProps {
    /** Routing parameters */
    params?: T;
    /** The routing stack information of router */
    items?: (BreadcrumbSeparatorType | BreadcrumbItemType)[];
    /** Custom separator */
    separator?: React.ReactNode;
}
