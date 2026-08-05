import React from "react";
import { MenuItemGroupProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMenuItemGroup = React.lazy(() =>
    import(/* webpackChunkName: "async-menu" */ "../../fragments/async/navigation/MenuCompounds").then((module) => ({
        default: module.MenuItemGroup,
    }))
);

/** Menu.ItemGroup */
const MenuItemGroup = (props: MenuItemGroupProps) => (
    <AsyncBoundary
        componentName="MenuItemGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMenuItemGroup {...props} />
    </AsyncBoundary>
);

export default MenuItemGroup;
