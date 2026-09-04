import React from "react";
import { StepsProps } from "props/navigation";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySteps = React.lazy(() => import(/* webpackChunkName: "async-navigation" */ "../../fragments/Steps"));

/** Steps */
const Steps = (props: StepsProps) => (
    <AsyncBoundary
        componentName="Steps"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySteps {...props} />
    </AsyncBoundary>
);

export default Steps;
