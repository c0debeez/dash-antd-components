import React from "react";
import { Space as AntdSpace } from "antd";
import { omit } from "ramda";
import { SpaceCompactProps } from "props/layout";

/**
 * Compact
 */
const Compact = (props: SpaceCompactProps) => {
    const { children, block, direction, size, loading_state, ...others } = props;
    return (
        <AntdSpace.Compact
            block={block}
            direction={direction}
            size={size}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace.Compact>
    );
};

Compact.defaultProps = {
    block: false,
    direction: "horizontal",
    size: "middle",
};

export default Compact;
