import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "props/layout";

/**
 * Header
 */
const Header = (props: LayoutProps) => {
    const { children, loading_state, ...others } = props;
    return (
        <AntdLayout.Header
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout.Header>
    );
};

Header.defaultProps = {};

export default Header;
