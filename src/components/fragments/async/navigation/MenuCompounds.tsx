import React from "react";
import AntdMenu from "antd/es/menu";
import { MenuDividerProps, MenuItemGroupProps, MenuItemProps, SubMenuProps } from "props/shared/compound";
import { Compound } from "../../Compound";

export const MenuDivider = (props: MenuDividerProps) => (
    <Compound component={AntdMenu.Divider} dashProps={props} eventMode="none" />
);

export const MenuItem = (props: MenuItemProps) => (
    <Compound component={AntdMenu.Item} dashProps={props} eventMode="none" />
);

export const MenuItemGroup = (props: MenuItemGroupProps) => (
    <Compound component={AntdMenu.ItemGroup} dashProps={props} eventMode="none" />
);

export const SubMenu = (props: SubMenuProps) => (
    <Compound component={AntdMenu.SubMenu} dashProps={props} eventMode="none" />
);
