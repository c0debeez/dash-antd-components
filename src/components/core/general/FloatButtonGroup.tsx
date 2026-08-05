import React from "react";
import { FloatButtonGroupProps } from "props/button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFloatButtonGroup = React.lazy(
    () => import(/* webpackChunkName: "async-floating" */ "../../fragments/FloatButtonGroup")
);

/** FloatButtonGroup */
const FloatButtonGroup = (props: FloatButtonGroupProps) => (
    <AsyncBoundary
        componentName="FloatButtonGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFloatButtonGroup {...props} />
    </AsyncBoundary>
);

export default FloatButtonGroup;
