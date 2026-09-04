import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonNodeProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SkeletonNode = (props: SkeletonNodeProps) => (
    <AntdSkeleton.Node
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdSkeleton.Node
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    >
        {renderDashSlot(props.children)}
    </AntdSkeleton.Node>
);
export default SkeletonNode;
