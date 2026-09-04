import React from "react";
import { FloatButtonProps } from "props/general/Button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFloatButton = React.lazy(
    () => import(/* webpackChunkName: "async-navigation" */ "../../fragments/FloatButton")
);

/** FloatButton */
const FloatButton = (props: FloatButtonProps) => (
    <AsyncBoundary
        componentName="FloatButton"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyFloatButton {...props} />
    </AsyncBoundary>
);

export default FloatButton;
