import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "props/layout";

/**
 * Layout
 */
const Layout = (props: LayoutProps) => {
    const { children, hasSider, loading_state, ...others } = props;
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

Layout.defaultProps = {};

export default Layout;
