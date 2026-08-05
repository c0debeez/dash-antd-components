import React from "react";
import { SkeletonAvatarProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySkeletonAvatar = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonAvatar")
);

/** Ant Design Skeleton.Avatar. */
const SkeletonAvatar = (props: SkeletonAvatarProps) => (
    <AsyncBoundary
        componentName="SkeletonAvatar"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySkeletonAvatar {...props} />
    </AsyncBoundary>
);
export default SkeletonAvatar;
