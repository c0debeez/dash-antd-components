import React from "react";
import { SkeletonNodeProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyNodeSkeleton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonNode")
);

/** Ant Design Skeleton.Node. */
const NodeSkeleton = (props: SkeletonNodeProps) => (
    <AsyncBoundary
        componentName="NodeSkeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyNodeSkeleton {...props} />
    </AsyncBoundary>
);
export default NodeSkeleton;
