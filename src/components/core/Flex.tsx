import React from "react";
import { Flex as AntdFlex } from "antd";
import { FlexProps } from "../../props/layout";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** Flex */
const Flex = ({
    children,
    vertical = false,
    wrap = "nowrap",
    justify = "normal",
    align = "normal",
    flex = "normal",
    component = "div",
    loading_state,
    ...others
}: FlexProps) => {
    return (
        <AntdFlex
            vertical={vertical}
            wrap={wrap}
            justify={justify}
            align={align}
            flex={flex}
            component={component}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdFlex>
    );
};

export default Flex;
