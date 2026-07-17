import React from "react";
import AntdInput from "antd/es/input";
import { InputOTPProps } from "props/compound";
import { resolveAntdProps, useAntdDashEventProps } from "utils/antd";
/** Input.OTP */
const InputOTP = (props: InputOTPProps) => (
    <AntdInput.OTP
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdInput.OTP
        >)}
        {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
        onInput={(inputValues) => props.setProps?.({ inputValues })}
    />
);
export default InputOTP;
