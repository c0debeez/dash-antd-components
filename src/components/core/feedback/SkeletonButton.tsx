import React from "react";
import { SkeletonButtonProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeletonButton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonButton")
);

/** Ant Design Skeleton.Button. */
const SkeletonButton = (props: SkeletonButtonProps) => (
    <AsyncBoundary
        componentName="SkeletonButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeletonButton {...props} />
    </AsyncBoundary>
);
export default SkeletonButton;
