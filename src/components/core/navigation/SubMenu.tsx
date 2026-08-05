import React from "react";
import { SubMenuProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySubMenu = React.lazy(() =>
    import(/* webpackChunkName: "async-menu" */ "../../fragments/async/navigation/MenuCompounds").then((module) => ({
        default: module.SubMenu,
    }))
);

/** Menu.SubMenu */
const SubMenu = (props: SubMenuProps) => (
    <AsyncBoundary
        componentName="SubMenu"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySubMenu {...props} />
    </AsyncBoundary>
);

export default SubMenu;
