import React from "react";
import { DrawerProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDrawer = React.lazy(() => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Drawer"));

/** Drawer */
const Drawer = (props: DrawerProps) => (
    <AsyncBoundary
        componentName="Drawer"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDrawer {...props} />
    </AsyncBoundary>
);

export default Drawer;
