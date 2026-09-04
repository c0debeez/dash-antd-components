import React from "react";
import { SkeletonImageProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyImageSkeleton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonImage")
);

/** Ant Design Skeleton.Image. */
const ImageSkeleton = (props: SkeletonImageProps) => (
    <AsyncBoundary
        componentName="ImageSkeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyImageSkeleton {...props} />
    </AsyncBoundary>
);
export default ImageSkeleton;
