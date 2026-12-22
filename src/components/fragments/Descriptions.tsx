import React, { useMemo } from "react";
import AntdDescriptions from "antd/es/descriptions";
import { DescriptionsProps } from "props/dataDisplay/Descriptions";
import { normalizeItemSlots, renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Descriptions */
const Descriptions = (props: DescriptionsProps) => {
    const { extra, items, loading_state, title } = props;
    const componentPath = getContextPath();
    const normalizedItems = useMemo(
        () => normalizeItemSlots(items, ["label", "children"], [...componentPath, "props", "items"]),
        [componentPath, items]
    );
    const Component = AntdDescriptions as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps({ ...props, items: undefined } as unknown as Record<string, unknown>, componentPath)}
            items={normalizedItems}
            title={renderDashSlotAtPath(title, [...componentPath, "props", "title"])}
            extra={renderDashSlotAtPath(extra, [...componentPath, "props", "extra"])}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Descriptions;
