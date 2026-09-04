import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonButtonProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SkeletonButton = (props: SkeletonButtonProps) => (
    <AntdSkeleton.Button
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdSkeleton.Button
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default SkeletonButton;
