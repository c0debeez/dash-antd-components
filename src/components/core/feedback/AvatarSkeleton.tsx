import React from "react";
import { SkeletonAvatarProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAvatarSkeleton = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/SkeletonAvatar")
);

/** Ant Design Skeleton.Avatar. */
const AvatarSkeleton = (props: SkeletonAvatarProps) => (
    <AsyncBoundary
        componentName="AvatarSkeleton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAvatarSkeleton {...props} />
    </AsyncBoundary>
);
export default AvatarSkeleton;
