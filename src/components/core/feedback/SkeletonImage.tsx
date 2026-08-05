import React from "react";
import { SkeletonImageProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeletonImage = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonImage")
);

/** Ant Design Skeleton.Image. */
const SkeletonImage = (props: SkeletonImageProps) => (
    <AsyncBoundary
        componentName="SkeletonImage"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeletonImage {...props} />
    </AsyncBoundary>
);
export default SkeletonImage;
