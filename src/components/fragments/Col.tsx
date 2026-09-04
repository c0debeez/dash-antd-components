import React from "react";
import AntdCol from "antd/es/col";
import { ColProps } from "props/layout";
import { omit } from "utils/object";
import { getLoadingState } from "utils/dash3";

/** Col */
const Col = ({ children, loading_state, ...others }: ColProps) => {
    return (
        <AntdCol data-dash-is-loading={getLoadingState(loading_state) || undefined} {...omit(["setProps"], others)}>
            {children}
        </AntdCol>
    );
};

export default Col;
