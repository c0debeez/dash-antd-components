import React from "react";
import AntdBadge from "antd/es/badge";
import { BadgeProps } from "props/dataDisplay/Badge";
import { getLoadingState } from "utils/dash3";
import { renderRefableChild, resolveAntdProps } from "utils/antd";

/** Badge */
const Badge = (props: BadgeProps) => {
    const { children, loading_state } = props;
    const resolvedProps = resolveAntdProps({
        dot: false,
        overflowCount: 99,
        showZero: false,
        ...props,
        children: undefined,
    }) as React.ComponentProps<typeof AntdBadge>;

    return (
        <AntdBadge {...resolvedProps} data-dash-is-loading={getLoadingState(loading_state) || undefined}>
            {children == null ? null : renderRefableChild(children)}
        </AntdBadge>
    );
};

export default Badge;
