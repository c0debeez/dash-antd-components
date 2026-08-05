import React, { useCallback } from "react";
import AntdSwitch from "antd/es/switch";
import { SwitchProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type SwitchRuntimeProps = SwitchProps & {
    clickedChecked?: boolean;
    n_blur?: number;
    n_clicks?: number;
    n_focus?: number;
};

/** Switch */
const Switch = (props: SwitchProps) => {
    const {
        children,
        clickedChecked: _clickedChecked,
        loading_state,
        n_blur,
        n_changes,
        n_clicks,
        n_focus,
        setProps,
        ...antdProps
    } = props as SwitchRuntimeProps;
    void _clickedChecked;
    const resolvedProps = resolveAntdProps(antdProps as unknown as Record<string, unknown>) as React.ComponentProps<
        typeof AntdSwitch
    >;
    const Component = AntdSwitch as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (checked: boolean) => {
            setProps?.({
                checked,
                ...("value" in props ? { value: checked } : {}),
                n_changes: (n_changes || 0) + 1,
            });
        },
        [n_changes, props, setProps]
    );
    const onClick = useCallback(
        (checked: boolean) =>
            setProps?.({
                clickedChecked: checked,
                n_clicks: (n_clicks || 0) + 1,
            }),
        [n_clicks, setProps]
    );
    const onFocus = useCallback(() => setProps?.({ n_focus: (n_focus || 0) + 1 }), [n_focus, setProps]);
    const onBlur = useCallback(() => setProps?.({ n_blur: (n_blur || 0) + 1 }), [n_blur, setProps]);

    return (
        <Component
            {...resolvedProps}
            checkedChildren={renderDashSlot(resolvedProps.checkedChildren)}
            unCheckedChildren={renderDashSlot(resolvedProps.unCheckedChildren)}
            onChange={onChange}
            onClick={onClick}
            onFocus={onFocus}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Switch;
