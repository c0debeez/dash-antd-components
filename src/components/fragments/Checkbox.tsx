import React, { useCallback } from "react";
import AntdCheckbox from "antd/es/checkbox";
import { CheckboxProps } from "props/antd";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Checkbox */
const Checkbox = (props: CheckboxProps) => {
    const { checked, children, loading_state, n_blur, n_changes, n_focus, setProps } = props;
    const Component = AntdCheckbox as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (event: { target: { checked: boolean } }) =>
            setProps?.({
                checked: event.target.checked,
                n_changes: (n_changes || 0) + 1,
            }),
        [n_changes, setProps]
    );
    const onFocus = useCallback(() => setProps?.({ n_focus: (n_focus || 0) + 1 }), [n_focus, setProps]);
    const onBlur = useCallback(() => setProps?.({ n_blur: (n_blur || 0) + 1 }), [n_blur, setProps]);

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            {...("checked" in props ? { checked, onChange } : {})}
            onFocus={onFocus}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Checkbox;
