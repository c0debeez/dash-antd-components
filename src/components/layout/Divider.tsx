import React from "react";
import { Divider as AntdDivider } from "antd";
import { DividerProps } from "props/layout";
import { omit } from "ramda";

/**
 * Divider
 */
const Divider = ({
    children,
    dashed = false,
    variant = "solid",
    orientation = "horizontal",
    plain = true,
    loading_state,
    ...others
}: DividerProps) => {
    return (
        <AntdDivider
            dashed={dashed}
            variant={variant}
            orientation={orientation}
            plain={plain}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdDivider>
    );
};

export default Divider;
