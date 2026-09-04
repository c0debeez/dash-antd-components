import React from "react";
import { ProgressProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyProgress = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Progress"));

/** Progress */
const Progress = (props: ProgressProps) => (
    <AsyncBoundary
        componentName="Progress"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyProgress {...props} />
    </AsyncBoundary>
);

export default Progress;
