import React from "react";
import AntdBadge from "antd/es/badge";
import { RibbonProps } from "props/dataDisplay/Ribbon";
import { omit } from "utils/object";
import { getContextPath, getLoadingState } from "utils/dash3";
import { renderDashSlotAtPath } from "utils/antd";

/** Ribbon */
const Ribbon = ({ children, placement = "end", loading_state, text, ...others }: RibbonProps) => {
    const componentPath = getContextPath();
    return (
        <AntdBadge.Ribbon
            placement={placement}
            text={renderDashSlotAtPath(text, [...componentPath, "props", "text"])}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...(omit(["setProps"], others) as unknown as React.ComponentProps<typeof AntdBadge.Ribbon>)}
        >
            <div style={{ width: "100%" }}>{children}</div>
        </AntdBadge.Ribbon>
    );
};

export default Ribbon;
