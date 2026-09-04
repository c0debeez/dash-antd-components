import React from "react";
import { MenuItem as MenuItemComponent } from "../../fragments/async/navigation/MenuCompounds";
import { MenuItemProps } from "props/shared/compound";

/** Menu.Item */
const MenuItem = (props: MenuItemProps) => <MenuItemComponent {...props} />;

export default MenuItem;
