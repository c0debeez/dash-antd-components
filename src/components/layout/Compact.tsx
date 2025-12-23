import React from "react";
import { Space as AntdSpace } from "antd";
import { omit } from "ramda";
import { SpaceCompactProps } from "props/layout";

/**
 * Compact
 */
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
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace.Compact>
    );
};

export default Compact;
