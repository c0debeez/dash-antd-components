import React from "react";
import { SkeletonInputProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeletonInput = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonInput")
);

/** Ant Design Skeleton.Input. */
const SkeletonInput = (props: SkeletonInputProps) => (
    <AsyncBoundary
        componentName="SkeletonInput"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeletonInput {...props} />
    </AsyncBoundary>
);
export default SkeletonInput;
