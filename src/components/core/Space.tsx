import React from "react";
import { Space as AntdSpace } from "antd";
import { omit } from "ramda";
import { SpaceProps } from "../../props/layout";
import { getLoadingState } from "../../utils/dash3";

/** Space */
const Space = ({
    children,
    direction = "horizontal",
    size = "small",
    wrap = false,
    loading_state,
    ...others
}: SpaceProps) => {
    return (
        <AntdSpace
            direction={direction}
            size={size}
            wrap={wrap}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace>
    );
};

export default Space;
