import React from "react";
import AntdMenu from "antd/es/menu";
import { MenuItemProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Menu.Item */
const MenuItem = (props: MenuItemProps) => <Compound component={AntdMenu.Item} dashProps={props} eventMode="none" />;

export default MenuItem;
