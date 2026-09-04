import React from "react";
import { MenuItemGroup as MenuItemGroupComponent } from "../../fragments/async/navigation/MenuCompounds";
import { MenuItemGroupProps } from "props/shared/compound";

/** Menu.ItemGroup */
const MenuItemGroup = (props: MenuItemGroupProps) => <MenuItemGroupComponent {...props} />;

export default MenuItemGroup;
