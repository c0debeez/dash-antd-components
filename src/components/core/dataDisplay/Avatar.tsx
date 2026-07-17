import React from "react";
import { AvatarProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAvatar = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Avatar")
);

/** Avatar */
const Avatar = (props: AvatarProps) => (
    <AsyncBoundary
        componentName="Avatar"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAvatar {...props} />
    </AsyncBoundary>
);

export default Avatar;
