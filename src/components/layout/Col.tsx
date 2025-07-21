import React from "react";
import { Col as AntdCol } from "antd";
import { ColProps } from "props/layout";
import { omit } from "ramda";

/**
 * Col
 */
const Col = (props: ColProps) => {
    const { children, offset, order, pull, push, span, loading_state, ...others } = props;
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

Col.defaultProps = {
    offset: 0,
    order: 0,
    pull: 0,
    push: 0,
    span: "none",
};

export default Col;
