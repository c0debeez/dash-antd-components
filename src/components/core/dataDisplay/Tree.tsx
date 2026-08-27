import React from "react";
import { TreeProps } from "props/dataDisplay/Tree";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTree = React.lazy(
    () => import(/* webpackChunkName: "async-tree" */ "../../fragments/async/dataDisplay/Tree")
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
