import React from "react";
import { Row as AntdRow } from "antd";
import { omit } from "ramda";
import { RowProps } from "../../props/layout";
import { getLoadingState } from "../../utils/dash3";


/** Row */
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdRow>
    );
};

export default Row;
