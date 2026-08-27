import React from "react";
import { CheckableTagProps } from "props/dataDisplay/CheckableTag";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCheckableTag = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/CheckableTag")
);

/** Individually controlled checkable tag. */
const CheckableTag = (props: CheckableTagProps) => (
    <AsyncBoundary
        componentName="CheckableTag"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCheckableTag {...props} />
    </AsyncBoundary>
);

export default CheckableTag;
