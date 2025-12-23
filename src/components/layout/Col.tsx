import React from "react";
import { Col as AntdCol } from "antd";
import { ColProps } from "props/layout";
import { omit } from "ramda";

/**
 * Col
 */
const Col = ({
    children,
    offset = 0,
    order = 0,
    pull = 0,
    push = 0,
    span = "none",
    loading_state,
    ...others
}: ColProps) => {
    return (
        <AntdCol
            offset={offset}
            order={order}
            pull={pull}
            push={push}
            span={span}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdCol>
    );
};

export default Col;
