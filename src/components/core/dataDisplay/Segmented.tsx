import React from "react";
import { SegmentedProps } from "props/dataDisplay/Segmented";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySegmented = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Segmented")
);

/** Segmented */
const Segmented = (props: SegmentedProps) => (
    <AsyncBoundary
        componentName="Segmented"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySegmented {...props} />
    </AsyncBoundary>
);

export default Segmented;
