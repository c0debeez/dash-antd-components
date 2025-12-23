import React, { useCallback } from "react";
import { Layout as AntdLayout } from "antd";
import { SiderProps } from "props/layout";

/**
 * Sider
 */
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
        [] // eslint-disable-line react-hooks/exhaustive-deps
    );
    const onCollapse = useCallback(
        (collapsed: boolean) => {
            setProps({ collapsed });
        },
        [] // eslint-disable-line react-hooks/exhaustive-deps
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
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdLayout.Sider>
    );
};

export default Sider;
