import React from "react";
import { AvatarGroupProps } from "props/dataDisplay/AvatarGroup";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAvatarGroup = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/AvatarGroup")
);

/** Groups avatars and collapses overflow using the max configuration. */
const AvatarGroup = (props: AvatarGroupProps) => (
    <AsyncBoundary
        componentName="AvatarGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAvatarGroup {...props} />
    </AsyncBoundary>
);

export default AvatarGroup;
