import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonInputProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SkeletonInput = (props: SkeletonInputProps) => (
    <AntdSkeleton.Input
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdSkeleton.Input
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default SkeletonInput;
