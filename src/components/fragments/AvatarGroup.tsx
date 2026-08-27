import React from "react";
import AntdAvatar from "antd/es/avatar";
import { AvatarGroupProps } from "props/dataDisplay/AvatarGroup";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const AvatarGroup = (props: AvatarGroupProps) => (
    <AntdAvatar.Group
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdAvatar.Group
        >)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    >
        {renderDashSlot(props.children)}
    </AntdAvatar.Group>
);
export default AvatarGroup;
