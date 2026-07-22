import React from "react";
import AntdMenu from "antd/es/menu";
import { MenuDividerProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Menu.Divider */
const MenuDivider = (props: MenuDividerProps) => (
    <Compound component={AntdMenu.Divider} dashProps={props} eventMode="none" />
);

export default MenuDivider;
