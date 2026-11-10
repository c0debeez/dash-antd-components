import React from "react";
import { InputProps } from "props/dataEntry/Input";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInput = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/Input")
);

/** Input */
const Input = (props: InputProps) => (
    <AsyncBoundary
        componentName="Input"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInput {...props} />
    </AsyncBoundary>
);

export default Input;
