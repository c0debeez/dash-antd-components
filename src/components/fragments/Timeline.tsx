import React, { useMemo } from "react";
import AntdTimeline from "antd/es/timeline";
import { TimelineProps } from "props/dataDisplay/Timeline";
import { cleanAntdProps, normalizeItemSlots, renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getChildProps, getContextPath, getLoadingState } from "utils/dash3";

type DashChild = React.ReactElement & {
    props: {
        componentPath?: unknown[];
        _dashprivate_layout?: { type: unknown; props: unknown };
    };
};

const normalizeTimelineChildren = (children: React.ReactNode, componentPath: unknown[]) =>
    React.Children.toArray(children).map((child, index) => {
        if (!React.isValidElement(child)) {
            return { content: child };
        }

        let childProps: Record<string, unknown>;
        try {
            childProps = (getChildProps(child as DashChild) || {}) as Record<string, unknown>;
        } catch {
            childProps = (child.props || {}) as Record<string, unknown>;
        }

        const { children: itemChildren, content, icon, title, ...restProps } = childProps;
        const childPath = (child as DashChild).props.componentPath || [...componentPath, "props", "children", index];
        const renderSlot = (slot: unknown, propName: string) =>
            renderDashSlotAtPath(slot as React.ReactNode, [...childPath, "props", propName]);

        return {
            ...cleanAntdProps(restProps),
            content: renderSlot(content ?? itemChildren, content === undefined ? "children" : "content"),
            ...(icon === undefined ? {} : { icon: renderSlot(icon, "icon") }),
            ...(title === undefined ? {} : { title: renderSlot(title, "title") }),
        };
    });

/** Timeline */
const Timeline = (props: TimelineProps) => {
    const { children, items, loading_state } = props;
    const componentPath = getContextPath();
    const normalizedItems = useMemo(
        () =>
            Array.isArray(items)
                ? normalizeItemSlots(items, ["content", "icon", "title"], [...componentPath, "props", "items"])
                : normalizeTimelineChildren(children, componentPath),
        [children, componentPath, items]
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
