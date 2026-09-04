import React from "react";
import AntdRow from "antd/es/row";
import { omit } from "utils/object";
import { RowProps } from "props/layout";
import { getLoadingState } from "utils/dash3";

/** Row */
const Row = ({ children, loading_state, ...others }: RowProps) => {
    const Component = AntdRow as React.ComponentType<Omit<RowProps, "setProps">>;

    return (
        <Component data-dash-is-loading={getLoadingState(loading_state) || undefined} {...omit(["setProps"], others)}>
            {children}
        </Component>
    );
};

export default Row;
