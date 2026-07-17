import React from "react";
import { TreeProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTree = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Tree")
);

/** Tree */
const Tree = (props: TreeProps) => (
    <AsyncBoundary
        componentName="Tree"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTree {...props} />
    </AsyncBoundary>
);

export default Tree;
