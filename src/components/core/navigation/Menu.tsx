import React from "react";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";
import { MenuProps } from "props/navigation/Menu";

const MenuComponent = React.lazy(() => import(/* webpackChunkName: "async-menu" */ "../../fragments/Menu"));

/** Menu */
const Menu = (props: MenuProps) => (
    <AsyncBoundary
        componentName="Menu"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <MenuComponent {...props} />
    </AsyncBoundary>
);

export default Menu;
