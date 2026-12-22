import React from "react";
import AntdLayout from "antd/es/layout";
import { LayoutProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Layout */
const Layout = ({ children, hasSider, loading_state, ...others }: LayoutProps) => {
    return (
        <AntdLayout
            hasSider={hasSider}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        >
            {children}
        </AntdLayout>
    );
};

export default Layout;
