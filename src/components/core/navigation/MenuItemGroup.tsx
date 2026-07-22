import React from "react";
import AntdMenu from "antd/es/menu";
import { MenuItemGroupProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Menu.ItemGroup */
const MenuItemGroup = (props: MenuItemGroupProps) => (
    <Compound component={AntdMenu.ItemGroup} dashProps={props} eventMode="none" />
);

export default MenuItemGroup;
