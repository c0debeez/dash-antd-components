import React from "react";
import AntdFlex from "antd/es/flex";
import { FlexProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Flex */
const Flex = ({ children, loading_state, ...others }: FlexProps) => {
    return (
        <AntdFlex data-dash-is-loading={getLoadingState(loading_state) || undefined} {...stripDashMetaProps(others)}>
            {children}
        </AntdFlex>
    );
};

export default Flex;
