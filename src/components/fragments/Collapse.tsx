import React, { useMemo } from "react";
import AntdCollapse from "antd/es/collapse";
import { CollapseProps } from "props/dataDisplay/Collapse";
import { normalizeItemSlots, normalizeRenderProp, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Collapse */
const Collapse = (props: CollapseProps) => {
    const { activeKey, children, items, loading_state, setProps } = props;
    const componentPath = getContextPath();
    const Component = AntdCollapse as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    resolved.expandIcon = normalizeRenderProp(resolved.expandIcon, ["props", "expandIcon"], true);
    const normalizedItems = useMemo(
        () => normalizeItemSlots(items, ["label", "children", "extra"], [...componentPath, "props", "items"]),
        [componentPath, items]
    );

    return (
        <Component
            {...resolved}
            items={normalizedItems}
            activeKey={activeKey}
            onChange={(nextActiveKey: string | string[]) => setProps?.({ activeKey: nextActiveKey })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Collapse;
