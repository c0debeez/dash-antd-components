import React from "react";
import { MenuItemProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMenuItem = React.lazy(() =>
    import(/* webpackChunkName: "async-menu" */ "../../fragments/async/navigation/MenuCompounds").then((module) => ({
        default: module.MenuItem,
    }))
);

/** Menu.Item */
const MenuItem = (props: MenuItemProps) => (
    <AsyncBoundary
        componentName="MenuItem"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMenuItem {...props} />
    </AsyncBoundary>
);

export default MenuItem;
