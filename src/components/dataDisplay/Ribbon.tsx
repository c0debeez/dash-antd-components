import React from "react";
import { Badge as AntdBadge } from "antd";
import { RibbonProps } from "props/badge";
import { omit } from "ramda";

/**
 * Ribbon
 */
const Ribbon = ({ children, placement = "end", loading_state, ...others }: RibbonProps) => {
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

export default Ribbon;
