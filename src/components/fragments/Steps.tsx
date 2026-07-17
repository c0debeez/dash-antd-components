import React, { useCallback } from "react";
import AntdSteps from "antd/es/steps";
import { StepsProps } from "props/navigation";
import { cleanAntdProps, normalizeItemSlots } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Steps */
const Steps = (props: StepsProps) => {
    const { children, clickable = false, items, loading_state, n_changes, setProps, ...antdProps } = props;
    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(
        items,
        ["title", "description", "content", "icon", "subTitle"],
        [...componentPath, "props", "items"]
    );
    const Component = AntdSteps as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (current: number) => setProps?.({ current, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            items={normalizedItems}
            onChange={clickable ? onChange : undefined}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Steps;
