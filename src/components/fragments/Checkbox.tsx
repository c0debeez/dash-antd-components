import React, { useCallback } from "react";
import AntdCheckbox, { type CheckboxChangeEvent } from "antd/es/checkbox";
import { CheckboxProps } from "props/dataEntry/Checkbox";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type CheckboxRuntimeProps = CheckboxProps & Pick<React.ComponentProps<typeof AntdCheckbox>, "onChange" | "onBlur">;

/** Checkbox */
const Checkbox = (props: CheckboxProps) => {
    const {
        checked,
        children,
        loading_state,
        n_blur,
        onChange: onFieldChange,
        onBlur: onFieldBlur,
        setProps,
    } = props as CheckboxRuntimeProps;
    const Component = AntdCheckbox as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (event: CheckboxChangeEvent) => {
            onFieldChange?.(event);
            setProps?.({
                checked: event.target.checked,
            });
        },
        [onFieldChange, setProps]
    );
    const onBlur = useCallback(
        (event: React.FocusEvent<HTMLInputElement>) => {
            onFieldBlur?.(event);
            setProps?.({ n_blur: (n_blur || 0) + 1 });
        },
        [n_blur, onFieldBlur, setProps]
    );

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            checked={checked}
            onChange={onChange}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Checkbox;
