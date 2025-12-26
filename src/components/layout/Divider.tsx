import React from "react";
import { Divider as AntdDivider } from "antd";
import { DividerProps } from "../../props/layout";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** Divider */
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdDivider>
    );
};

export default Divider;
