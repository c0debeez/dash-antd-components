import React from "react";
import AntdBadge from "antd/es/badge";
import { RibbonProps } from "props/dataDisplay/Ribbon";
import { omit } from "utils/object";
import { getLoadingState } from "utils/dash3";

/** Ribbon */
const Ribbon = ({ children, placement = "end", loading_state, ...others }: RibbonProps) => {
    return (
        <AntdBadge.Ribbon
            placement={placement}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...(omit(["setProps"], others) as unknown as React.ComponentProps<typeof AntdBadge.Ribbon>)}
        >
            <div style={{ width: "100%" }}>{children}</div>
        </AntdBadge.Ribbon>
    );
};

export default Ribbon;
