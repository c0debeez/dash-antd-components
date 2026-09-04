import React from "react";
import AntdLayout from "antd/es/layout";
import { omit } from "utils/object";
import { LayoutSectionProps } from "props/layout";
import { getLoadingState } from "utils/dash3";

/** Content */
const Content = ({ children, loading_state, ...others }: LayoutSectionProps) => {
    return (
        <AntdLayout.Content
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdLayout.Content>
    );
};

export default Content;
