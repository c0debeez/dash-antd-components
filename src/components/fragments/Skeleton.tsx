import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Skeleton */
const Skeleton = (props: SkeletonProps) => {
    const { children, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdSkeleton as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component {...resolved} data-dash-is-loading={getLoadingState(loading_state) || undefined}>
            {renderDashSlot(children)}
        </Component>
    );
};

export default Skeleton;
