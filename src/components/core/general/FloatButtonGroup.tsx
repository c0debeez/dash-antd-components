import React from "react";
import { FloatButtonGroupProps } from "props/general/Button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFloatButtonGroup = React.lazy(
    () => import(/* webpackChunkName: "async-navigation" */ "../../fragments/FloatButtonGroup")
);

/** FloatButtonGroup */
const FloatButtonGroup = (props: FloatButtonGroupProps) => (
    <AsyncBoundary
        componentName="FloatButtonGroup"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyFloatButtonGroup {...props} />
    </AsyncBoundary>
);

export default FloatButtonGroup;
