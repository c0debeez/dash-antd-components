import React from "react";
import { MenuProps } from "props/menu";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMenu = React.lazy(() => import(/* webpackChunkName: "async-menu" */ "../../fragments/Menu"));

/** Menu */
const Menu = (props: MenuProps) => (
    <AsyncBoundary
        componentName="Menu"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMenu {...props} />
    </AsyncBoundary>
);

export default Menu;
