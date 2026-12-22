import React from "react";
import AntdCol from "antd/es/col";
import { ColProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Col */
const Col = ({ children, loading_state, ...others }: ColProps) => {
    return (
        <AntdCol data-dash-is-loading={getLoadingState(loading_state) || undefined} {...stripDashMetaProps(others)}>
            {children}
        </AntdCol>
    );
};

export default Col;
