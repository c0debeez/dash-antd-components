import React from "react";
import { MenuDividerProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMenuDivider = React.lazy(() =>
    import(/* webpackChunkName: "async-menu" */ "../../fragments/async/navigation/MenuCompounds").then((module) => ({
        default: module.MenuDivider,
    }))
);

/** Menu.Divider */
const MenuDivider = (props: MenuDividerProps) => (
    <AsyncBoundary
        componentName="MenuDivider"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMenuDivider {...props} />
    </AsyncBoundary>
);

export default MenuDivider;
