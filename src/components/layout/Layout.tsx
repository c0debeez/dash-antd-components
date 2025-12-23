import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "props/layout";

/**
 * Layout
 */
const Layout = ({ children, hasSider, loading_state, ...others }: LayoutProps) => {
    return (
        <AntdLayout
            hasSider={hasSider}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout>
    );
};

export default Layout;
