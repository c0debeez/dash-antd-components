import React from "react";
import { Badge as AntdBadge } from "antd";
import { RibbonProps } from "props/badge";
import { omit } from "ramda";

/**
 * Ribbon
 */
const Ribbon = (props: RibbonProps) => {
    const { children, placement, loading_state, ...others } = props;
    return (
        <AntdBadge.Ribbon
            placement={placement}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdBadge.Ribbon>
    );
};

Ribbon.defaultProps = {
    placement: "end",
};

export default Ribbon;
