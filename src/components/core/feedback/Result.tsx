import React from "react";
import { ResultProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyResult = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Result"));

/** Result */
const Result = (props: ResultProps) => (
    <AsyncBoundary
        componentName="Result"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyResult {...props} />
    </AsyncBoundary>
);

export default Result;
