import React from "react";
import { InputOTPProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputOTP = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/InputOTP")
);

/** Input.OTP */
const InputOTP = (props: InputOTPProps) => (
    <AsyncBoundary
        componentName="InputOTP"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputOTP {...props} />
    </AsyncBoundary>
);

export default InputOTP;
