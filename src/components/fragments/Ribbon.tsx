import React from "react";
import AntdBadge from "antd/es/badge";
import { RibbonProps } from "props/badge";
import { omit } from "ramda";
import { getLoadingState } from "utils/dash3";
import { renderRefableChild } from "utils/antd";

/** Ribbon */
const Ribbon = ({ children, placement = "end", loading_state, ...others }: RibbonProps) => {
    return (
        <AntdBadge.Ribbon
            placement={placement}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...(omit(["setProps"], others) as unknown as React.ComponentProps<typeof AntdBadge.Ribbon>)}
        >
            {renderRefableChild(children)}
        </AntdBadge.Ribbon>
    );
};

export default Ribbon;
