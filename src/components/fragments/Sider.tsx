import React, { useCallback } from "react";
import AntdLayout from "antd/es/layout";
import { SiderProps } from "props/layout";
import { omit } from "ramda";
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
    n_collapses = 0,
    n_breakpoints = 0,
    loading_state,
    setProps,
    ...others
}: SiderProps) => {
    const onBreakpoint = useCallback(
        (broken: boolean) => {
            setProps?.({ breakpointBroken: broken, n_breakpoints: n_breakpoints + 1 });
        },
        [n_breakpoints, setProps]
    );
    const onCollapse = useCallback(
        (collapsed: boolean, type: "clickTrigger" | "responsive") => {
            setProps?.({ collapsed, collapseType: type, n_collapses: n_collapses + 1 });
        },
        [n_collapses, setProps]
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
            {...omit(
                [
                    "breakpointBroken",
                    "collapseType",
                    "n_collapses",
                    "n_breakpoints",
                    "persistence",
                    "persisted_props",
                    "persistence_type",
                    "setProps",
                ],
                others as Record<string, unknown>
            )}
        >
            {children}
        </AntdLayout.Sider>
    );
};

export default Sider;
