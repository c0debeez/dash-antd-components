import React from "react";
import { FloatButtonProps } from "props/button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFloatButton = React.lazy(
    () => import(/* webpackChunkName: "async-floating" */ "../../fragments/FloatButton")
);

/** FloatButton */
const FloatButton = (props: FloatButtonProps) => (
    <AsyncBoundary
        componentName="FloatButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFloatButton {...props} />
    </AsyncBoundary>
);

export default FloatButton;
