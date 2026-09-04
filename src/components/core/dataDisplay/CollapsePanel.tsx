import React from "react";
import { CollapsePanelProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCollapsePanel = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/CollapsePanel")
);

/** Collapse.Panel */
const CollapsePanel = (props: CollapsePanelProps) => (
    <AsyncBoundary
        componentName="CollapsePanel"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCollapsePanel {...props} />
    </AsyncBoundary>
);

export default CollapsePanel;
