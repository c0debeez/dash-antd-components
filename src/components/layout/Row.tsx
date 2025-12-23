import React from "react";
import { Row as AntdRow } from "antd";
import { omit } from "ramda";
import { RowProps } from "props/layout";

/**
 * Row
 */
const Row = ({
    children,
    gutter = 0,
    align = "top",
    justify = "start",
    wrap = true,
    loading_state,
    ...others
}: RowProps) => {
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

export default Row;
