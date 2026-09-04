import React from "react";
import { AlertErrorBoundaryProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAlertErrorBoundary = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/AlertErrorBoundary")
);

/** Ant Design Alert.ErrorBoundary adapted for Dash children. */
const AlertErrorBoundary = (props: AlertErrorBoundaryProps) => (
    <AsyncBoundary
        componentName="AlertErrorBoundary"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAlertErrorBoundary {...props} />
    </AsyncBoundary>
);

export default AlertErrorBoundary;
