import React from "react";
import { AlertProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAlert = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Alert"));

/** Alert */
const Alert = (props: AlertProps) => (
    <AsyncBoundary
        componentName="Alert"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAlert {...props} />
    </AsyncBoundary>
);

export default Alert;
