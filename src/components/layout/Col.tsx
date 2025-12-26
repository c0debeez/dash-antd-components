import React from "react";
import { Col as AntdCol } from "antd";
import { ColProps } from "../../props/layout";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** Col */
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdCol>
    );
};

export default Col;
