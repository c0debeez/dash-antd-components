import React, { useCallback, useRef } from "react";
import AntdLayout from "antd/es/layout";
import { SiderProps } from "props/layout";
import { omit } from "utils/object";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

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
    classNames,
    styles,
    loading_state,
    setProps,
    persistence,
    ...others
}: SiderProps) => {
    const initialBreakpoint = useRef(true);
    const preserveCollapsed = useRef(false);
    const functionContext = { component: "Sider", id: others.id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdLayout.Sider
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdLayout.Sider
    >["styles"];
    const onBreakpoint = useCallback(
        (broken: boolean) => {
            // Ant Design expands on its initial desktop breakpoint notification.
            // Keep Dash's restored preference; subsequent breakpoint changes still apply.
            preserveCollapsed.current = initialBreakpoint.current && !broken && Boolean(persistence);
            initialBreakpoint.current = false;
            setProps?.({ breakpointBroken: broken });
        },
        [setProps, persistence]
    );
    const onCollapse = useCallback(
        (collapsed: boolean, type: "clickTrigger" | "responsive") => {
            if (type === "responsive" && !collapsed && preserveCollapsed.current) {
                preserveCollapsed.current = false;
                return;
            }
            setProps?.({ collapsed, collapseType: type });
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
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            onBreakpoint={onBreakpoint}
            onCollapse={onCollapse}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(
                ["breakpointBroken", "collapseType", "persistence", "persisted_props", "persistence_type", "setProps"],
                others as Record<string, unknown>
            )}
        >
            {children}
        </AntdLayout.Sider>
    );
};

export default Sider;
