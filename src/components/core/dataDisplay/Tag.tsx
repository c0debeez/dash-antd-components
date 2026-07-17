import React from "react";
import { TagProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTag = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Tag")
);

/** Tag */
const Tag = (props: TagProps) => (
    <AsyncBoundary
        componentName="Tag"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTag {...props} />
    </AsyncBoundary>
);

export default Tag;
