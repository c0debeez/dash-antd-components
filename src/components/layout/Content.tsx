import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "props/layout";

/**
 * Content
 */
const Content = (props: LayoutProps) => {
    const { children, loading_state, ...others } = props;
    return (
        <AntdLayout.Content
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout.Content>
    );
};

Content.defaultProps = {};

export default Content;
