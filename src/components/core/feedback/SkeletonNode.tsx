import React from "react";
import { SkeletonNodeProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeletonNode = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonNode")
);

/** Ant Design Skeleton.Node. */
const SkeletonNode = (props: SkeletonNodeProps) => (
    <AsyncBoundary
        componentName="SkeletonNode"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeletonNode {...props} />
    </AsyncBoundary>
);
export default SkeletonNode;
