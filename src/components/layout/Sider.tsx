import React, { useCallback } from "react";
import { Layout as AntdLayout } from "antd";
import { SiderProps } from "props/layout";

/**
 * Sider
 */
const Sider = (props: SiderProps) => {
    const {
        children,
        collapsed,
        collapsedWidth,
        collapsible,
        defaultCollapsed,
        reverseArrow,
        theme,
        width,
        loading_state,
        setProps,
        ...others
    } = props;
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
Sider.defaultProps = {
    collapsedWidth: 80,
    collapsible: false,
    defaultCollapsed: false,
    reverseArrow: false,
    theme: "dark",
    width: 200,
};

export default Sider;
