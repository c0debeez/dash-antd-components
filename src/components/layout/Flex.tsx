import React from "react";
import { Flex as AntdFlex } from "antd";
import { FlexProps } from "props/layout";
import { omit } from "ramda";

/**
 * Flex
 */
const Flex = (props: FlexProps) => {
    const { children, vertical, wrap, justify, align, flex, component, loading_state, ...others } = props;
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

Flex.defaultProps = {
    vertical: false,
    wrap: "nowrap",
    justify: "normal",
    align: "normal",
    flex: "normal",
    component: "div",
};

export default Flex;
