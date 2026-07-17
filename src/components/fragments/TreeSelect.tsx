import React, { useCallback } from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** TreeSelect */
const TreeSelect = (props: TreeSelectProps) => {
    const { children, loading_state, setProps } = props;
    const Component = AntdTreeSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const dashEventProps = useAntdDashEventProps(props as unknown as Record<string, unknown>);
    const onOpenChange = useCallback((open: boolean) => setProps?.({ open }), [setProps]);

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            {...dashEventProps}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default TreeSelect;
