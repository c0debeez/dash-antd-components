import { useDashInputEvents } from "../../../../hooks/useDashInputEvents";
import React from "react";
import AntdInput from "antd/es/input";
import { PasswordInputProps } from "props/shared/compound";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
/** Input.Password */
const PasswordInput = (props: PasswordInputProps) => {
    const { loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const visibilityToggleConfig =
        props.visibilityToggle && typeof props.visibilityToggle === "object" ? props.visibilityToggle : {};
    const visibilityToggle =
        props.visibilityToggle === false
            ? false
            : {
                  ...visibilityToggleConfig,
                  ...(props.visible === undefined ? {} : { visible: props.visible }),
                  onVisibleChange: (visible: boolean) => props.setProps?.({ visible }),
              };
    return (
        <AntdInput.Password
            {...(resolved as React.ComponentProps<typeof AntdInput.Password>)}
            {...useDashInputEvents(props as unknown as Record<string, unknown>)}
            visibilityToggle={visibilityToggle}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};
export default PasswordInput;
