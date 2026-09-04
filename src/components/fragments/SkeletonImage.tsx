import React from "react";
import AntdSkeleton from "antd/es/skeleton";
import { SkeletonImageProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SkeletonImage = (props: SkeletonImageProps) => (
    <AntdSkeleton.Image
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdSkeleton.Image
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default SkeletonImage;
