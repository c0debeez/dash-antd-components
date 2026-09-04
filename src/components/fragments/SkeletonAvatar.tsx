import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonAvatarProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SkeletonAvatar = (props: SkeletonAvatarProps) => (
    <AntdSkeleton.Avatar
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdSkeleton.Avatar
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default SkeletonAvatar;
