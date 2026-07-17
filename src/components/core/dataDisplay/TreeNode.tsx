import React from "react";
import { TreeNodeProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTreeNode = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/TreeNode")
);

/** Tree.TreeNode */
const TreeNode = (props: TreeNodeProps) => (
    <AsyncBoundary
        componentName="TreeNode"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTreeNode {...props} />
    </AsyncBoundary>
);

export default TreeNode;
