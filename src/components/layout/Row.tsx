import React from "react";
import { Row as AntdRow } from "antd";
import { omit } from "ramda";
import { RowProps } from "props/layout";

/**
 * Row
 */
const Row = (props: RowProps) => {
    const { children, gutter, align, justify, wrap, loading_state, ...others } = props;
    return (
        <AntdRow
            gutter={gutter}
            align={align}
            justify={justify}
            wrap={wrap}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdRow>
    );
};

Row.defaultProps = {
    align: "top",
    gutter: 0,
    justify: "start",
    wrap: true,
};

export default Row;
