import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "../../props/layout";
import { getLoadingState } from "../../utils/dash3";

/** Layout */
const Layout = ({ children, hasSider, loading_state, ...others }: LayoutProps) => {
    return (
        <AntdLayout
            hasSider={hasSider}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout>
    );
};

export default Layout;
