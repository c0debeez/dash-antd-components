import React from "react";
import { TreeSelectProps } from "props/dataEntry/TreeSelect";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTreeSelect = React.lazy(
    () => import(/* webpackChunkName: "async-tree" */ "../../fragments/async/dataEntry/TreeSelect")
);

/** TreeSelect */
const TreeSelect = (props: TreeSelectProps) => (
    <AsyncBoundary
        componentName="TreeSelect"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTreeSelect {...props} />
    </AsyncBoundary>
);

export default TreeSelect;
