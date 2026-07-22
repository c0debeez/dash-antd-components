import React from "react";
import AntdMenu from "antd/es/menu";
import { SubMenuProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Menu.SubMenu */
const SubMenu = (props: SubMenuProps) => <Compound component={AntdMenu.SubMenu} dashProps={props} eventMode="none" />;

export default SubMenu;
