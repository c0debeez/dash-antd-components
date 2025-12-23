import React from "react";
import { Space as AntdSpace } from "antd";
import { omit } from "ramda";
import { SpaceProps } from "props/layout";

/**
 * Space
 */
const Space = ({ children, direction = "horizontal", size = "small", wrap = false, loading_state, ...others }: SpaceProps) => {
    return (
        <AntdSpace
            direction={direction}
            size={size}
            wrap={wrap}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace>
    );
};

export default Space;
