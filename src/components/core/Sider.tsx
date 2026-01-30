import React, { useCallback } from "react";
import { Layout as AntdLayout } from "antd";
import { SiderProps } from "props/layout";
import { getLoadingState } from "utils/dash3";

/** Sider */
const Sider = ({
    children,
    collapsed,
    collapsedWidth = 80,
    collapsible = false,
    defaultCollapsed = false,
    reverseArrow = false,
    theme = "dark",
    width = 200,
    loading_state,
    setProps,
    ...others
}: SiderProps) => {
    const onBreakpoint = useCallback(
        (broken: boolean) => {
            setProps({ breakpointBroken: broken });
        },
        [setProps]
    );
    const onCollapse = useCallback(
        (collapsed: boolean) => {
            setProps({ collapsed });
        },
        [setProps]
    );
    return (
        <AntdLayout.Sider
            collapsed={collapsed}
            defaultCollapsed={defaultCollapsed}
            collapsedWidth={collapsedWidth}
            collapsible={collapsible}
            reverseArrow={reverseArrow}
            theme={theme}
            width={width}
            onBreakpoint={onBreakpoint}
            onCollapse={onCollapse}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdLayout.Sider>
    );
};

export default Sider;
