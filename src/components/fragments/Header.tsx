import React from "react";
import AntdLayout from "antd/es/layout";
import { LayoutSectionProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Header */
const Header = ({ children, loading_state, ...others }: LayoutSectionProps) => {
    return (
        <AntdLayout.Header
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        >
            {children}
        </AntdLayout.Header>
    );
};

export default Header;
