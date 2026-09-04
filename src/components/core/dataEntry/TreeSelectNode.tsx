import React from "react";
import { TreeSelectNodeProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTreeSelectNode = React.lazy(
    () => import(/* webpackChunkName: "async-tree" */ "../../fragments/async/dataEntry/TreeSelectNode")
);

/** TreeSelect.TreeNode */
const TreeSelectNode = (props: TreeSelectNodeProps) => (
    <AsyncBoundary
        componentName="TreeSelectNode"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTreeSelectNode {...props} />
    </AsyncBoundary>
);

export default TreeSelectNode;
