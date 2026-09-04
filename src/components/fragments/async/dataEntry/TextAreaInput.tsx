import React from "react";
import AntdInput from "antd/es/input";
import { TextAreaInputProps } from "props/shared/compound";
import { resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Input.TextArea */
const TextAreaInput = (props: TextAreaInputProps) => {
    const { loading_state } = props;

    return (
        <AntdInput.TextArea
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdInput.TextArea
            >)}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default TextAreaInput;
