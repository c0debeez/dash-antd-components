import React from "react";
import { Space as AntdSpace } from "antd";
import { omit } from "ramda";
import { SpaceCompactProps } from "../../props/layout";
import { getLoadingState } from "../../utils/dash3";

/** Compact */
const Compact = ({
    children,
    block = false,
    orientation = "horizontal",
    size = "middle",
    loading_state,
    ...others
}: SpaceCompactProps) => {
    return (
        <AntdSpace.Compact
            block={block}
            orientation={orientation}
            size={size}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace.Compact>
    );
};

export default Compact;
