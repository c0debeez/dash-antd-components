import React, { useMemo } from "react";
import AntdTimeline from "antd/es/timeline";
import { TimelineProps } from "props/dataDisplay/Timeline";
import { normalizeItemSlots, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Timeline */
const Timeline = (props: TimelineProps) => {
    const { items, loading_state } = props;
    const componentPath = getContextPath();
    const normalizedItems = useMemo(
        () => normalizeItemSlots(items, ["content", "icon", "title"], [...componentPath, "props", "items"]),
        [componentPath, items]
    );
    const Component = AntdTimeline as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);

    return (
        <Component
            {...resolved}
            items={normalizedItems}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Timeline;
