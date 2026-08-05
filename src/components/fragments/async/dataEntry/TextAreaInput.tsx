import React from "react";
import AntdInput from "antd/es/input";
import { TextAreaInputProps } from "props/compound";
import { resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type TextAreaDashProps = TextAreaInputProps & {
    n_clears?: number;
};

/** Input.TextArea */
const TextAreaInput = (props: TextAreaInputProps) => {
    const { loading_state } = props;
    const { n_clears } = props as TextAreaDashProps;
    const clearProps: Partial<TextAreaDashProps> = {
        n_clears: (n_clears || 0) + 1,
    };

    return (
        <AntdInput.TextArea
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdInput.TextArea
            >)}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            onClear={() => props.setProps?.(clearProps)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};
export default TextAreaInput;
