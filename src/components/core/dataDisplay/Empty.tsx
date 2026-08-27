import React from "react";
import { EmptyProps } from "props/dataDisplay/Empty";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyEmpty = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Empty")
);

/** Empty */
const Empty = (props: EmptyProps) => (
    <AsyncBoundary
        componentName="Empty"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyEmpty {...props} />
    </AsyncBoundary>
);

export default Empty;
