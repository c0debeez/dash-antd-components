import React from "react";
import { PasswordInputProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyPasswordInput = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/PasswordInput")
);

/** Input.Password */
const PasswordInput = (props: PasswordInputProps) => (
    <AsyncBoundary
        componentName="PasswordInput"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyPasswordInput {...props} />
    </AsyncBoundary>
);

export default PasswordInput;
