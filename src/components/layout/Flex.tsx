import React from "react";
import { Flex as AntdFlex } from "antd";
import { FlexProps } from "props/layout";
import { omit } from "ramda";

/**
 * Flex
 */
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
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdFlex>
    );
};

export default Flex;
