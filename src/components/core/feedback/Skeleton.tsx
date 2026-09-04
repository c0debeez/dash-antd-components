import React from "react";
import { SkeletonProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeleton = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Skeleton"));

/** Skeleton */
const Skeleton = (props: SkeletonProps) => (
    <AsyncBoundary
        componentName="Skeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeleton {...props} />
    </AsyncBoundary>
);

export default Skeleton;
