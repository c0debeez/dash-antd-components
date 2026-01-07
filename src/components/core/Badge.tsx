import React from "react";
import { Badge as AntdBadge } from "antd";
import { BadgeProps } from "../../props/badge";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** Badge */
const Badge = (props: BadgeProps) => {
    const { children, loading_state, dot = false, overflowCount = 99, showZero = false, ...others } = props;
    return (
        <AntdBadge
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            dot={dot}
            overflowCount={overflowCount}
            showZero={showZero}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdBadge>
    );
};

export default Badge;
