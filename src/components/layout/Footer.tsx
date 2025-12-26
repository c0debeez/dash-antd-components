import React from "react";
import { Layout as AntdLayout } from "antd";
import { omit } from "ramda";
import { LayoutProps } from "../../props/layout";
import { getLoadingState } from "../../utils/dash3";

/** Footer */
const Footer = ({ children, loading_state, ...others }: LayoutProps) => {
    return (
        <AntdLayout.Footer
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout.Footer>
    );
};

export default Footer;
