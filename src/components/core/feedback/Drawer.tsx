import React from "react";
import { DrawerProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDrawer = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Drawer"));

/** Drawer */
const Drawer = (props: DrawerProps) => (
    <AsyncBoundary
        componentName="Drawer"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyDrawer {...props} />
    </AsyncBoundary>
);

export default Drawer;
