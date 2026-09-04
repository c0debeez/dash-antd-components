import React from "react";
import { TabsProps } from "props/navigation";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTabs = React.lazy(() => import(/* webpackChunkName: "async-navigation" */ "../../fragments/Tabs"));

/** Tabs */
const Tabs = (props: TabsProps) => (
    <AsyncBoundary
        componentName="Tabs"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTabs {...props} />
    </AsyncBoundary>
);

export default Tabs;
