import React from "react";
import AntdSpace from "antd/es/space";
import { omit } from "ramda";
import { SpaceCompactProps } from "props/layout";
import { getLoadingState } from "utils/dash3";

/** SpaceCompact */
const SpaceCompact = ({
    children,
    size = "middle",
    orientation = "horizontal",
    vertical = false,
    block = false,
    loading_state,
    ...others
}: SpaceCompactProps) => {
    return (
        <AntdSpace.Compact
            size={size}
            orientation={orientation}
            vertical={vertical}
            block={block}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace.Compact>
    );
};

export default SpaceCompact;
