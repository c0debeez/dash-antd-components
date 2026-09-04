import React from "react";
import { SkeletonButtonProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyButtonSkeleton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonButton")
);

/** Ant Design Skeleton.Button. */
const ButtonSkeleton = (props: SkeletonButtonProps) => (
    <AsyncBoundary
        componentName="ButtonSkeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyButtonSkeleton {...props} />
    </AsyncBoundary>
);
export default ButtonSkeleton;
