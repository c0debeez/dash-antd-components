import React from "react";
import { Divider as AntdDivider } from "antd";
import { DividerProps } from "props/layout";
import { omit } from "ramda";

/**
 * Divider
 */
const Divider = (props: DividerProps) => {
    const { children, dashed, variant, orientation, plain, type, loading_state, ...others } = props;
    return (
        <AntdDivider
            dashed={dashed}
            variant={variant}
            orientation={orientation}
            plain={plain}
            type={type}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdDivider>
    );
};

Divider.defaultProps = {
    dashed: false,
    variant: "solid",
    orientation: "center",
    plain: true,
    type: "horizontal",
};

export default Divider;
