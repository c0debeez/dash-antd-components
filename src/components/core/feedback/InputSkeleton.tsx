import React from "react";
import { SkeletonInputProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputSkeleton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonInput")
);

/** Ant Design Skeleton.Input. */
const InputSkeleton = (props: SkeletonInputProps) => (
    <AsyncBoundary
        componentName="InputSkeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputSkeleton {...props} />
    </AsyncBoundary>
);
export default InputSkeleton;
