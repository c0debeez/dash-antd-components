import React from "react";
import AntdLayout from "antd/es/layout";
import { LayoutSectionProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Footer */
const Footer = ({ children, loading_state, ...others }: LayoutSectionProps) => {
    return (
        <AntdLayout.Footer
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        >
            {children}
        </AntdLayout.Footer>
    );
};

export default Footer;
