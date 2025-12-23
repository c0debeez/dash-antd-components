import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "props/layout";

/**
 * Header
 */
const Header = ({ children, loading_state, ...others }: LayoutProps) => {
    return (
        <AntdLayout.Header
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout.Header>
    );
};

export default Header;
