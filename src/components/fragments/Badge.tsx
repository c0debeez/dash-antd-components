import React from "react";
import AntdBadge from "antd/es/badge";
import { BadgeProps } from "props/badge";
import { omit } from "ramda";
import { getLoadingState } from "utils/dash3";
import { renderRefableChild } from "utils/antd";

/** Badge */
const Badge = (props: BadgeProps) => {
    const { children, loading_state, dot = false, overflowCount = 99, showZero = false, ...others } = props;
    return (
        <AntdBadge
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            dot={dot}
            overflowCount={overflowCount}
            showZero={showZero}
            {...(omit(["setProps"], others) as unknown as React.ComponentProps<typeof AntdBadge>)}
        >
            {children == null ? null : renderRefableChild(children)}
        </AntdBadge>
    );
};

export default Badge;
