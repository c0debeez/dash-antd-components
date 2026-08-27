import React, { useMemo } from "react";
import AntdDescriptions from "antd/es/descriptions";
import { DescriptionsProps } from "props/dataDisplay/Descriptions";
import { normalizeItemSlots, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Descriptions */
const Descriptions = (props: DescriptionsProps) => {
    const { children, extra, items, loading_state, title } = props;
    const componentPath = getContextPath();
    const normalizedItems = useMemo(
        () => normalizeItemSlots(items, ["label", "children"], [...componentPath, "props", "items"]),
        [componentPath, items]
    );
    const Component = AntdDescriptions as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            items={normalizedItems}
            title={renderDashSlot(title)}
            extra={renderDashSlot(extra)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Descriptions;
