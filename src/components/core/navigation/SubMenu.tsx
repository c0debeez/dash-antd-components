import React from "react";
import { SubMenu as SubMenuComponent } from "../../fragments/async/navigation/MenuCompounds";
import { SubMenuProps } from "props/shared/compound";

/** Menu.SubMenu */
const SubMenu = (props: SubMenuProps) => <SubMenuComponent {...props} />;

export default SubMenu;
