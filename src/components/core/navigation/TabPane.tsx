import React from "react";
import { TabPaneProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTabPane = React.lazy(
    () => import(/* webpackChunkName: "async-navigation" */ "../../fragments/async/navigation/TabPane")
);

/** Tabs.TabPane */
const TabPane = (props: TabPaneProps) => (
    <AsyncBoundary
        componentName="TabPane"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTabPane {...props} />
    </AsyncBoundary>
);

export default TabPane;
