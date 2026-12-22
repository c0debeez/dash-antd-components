import React from "react";
import AntdSpace from "antd/es/space";
import { CompactSpaceProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** CompactSpace */
const CompactSpace = ({
    children,
    size = "medium",
    orientation = "horizontal",
    vertical = false,
    block = false,
    loading_state,
    ...others
}: CompactSpaceProps) => {
    return (
        <AntdSpace.Compact
            size={size}
            orientation={orientation}
            vertical={vertical}
            block={block}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        >
            {children}
        </AntdSpace.Compact>
    );
};

export default CompactSpace;
