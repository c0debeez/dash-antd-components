import React from "react";
import { OTPInputProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyOTPInput = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/OTPInput")
);

/** Input.OTP */
const OTPInput = (props: OTPInputProps) => (
    <AsyncBoundary
        componentName="OTPInput"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyOTPInput {...props} />
    </AsyncBoundary>
);

export default OTPInput;
