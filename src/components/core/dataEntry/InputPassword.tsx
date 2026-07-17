import React from "react";
import { InputPasswordProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputPassword = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/InputPassword")
);

/** Input.Password */
const InputPassword = (props: InputPasswordProps) => (
    <AsyncBoundary
        componentName="InputPassword"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputPassword {...props} />
    </AsyncBoundary>
);

export default InputPassword;
