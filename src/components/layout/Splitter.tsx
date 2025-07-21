import React from "react";
import { Splitter as AntdSplitter } from "antd";
import { SplitterProps } from "props/layout";
import { renderDashComponents } from "dash-extensions-js";
import { omit } from "ramda";

/**
 * Splitter
 */
const Splitter = (props: SplitterProps) => {
    const { children, layout, loading_state, ...others } = props;
    return (
        <AntdSplitter
            layout={layout}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        >
            {React.Children.map(children, (child, index) => {
                if (React.isValidElement(child)) {
                    const childProps = child.props._dashprivate_layout.props;
                    const renderedProps = renderDashComponents(omit(["children"], childProps), []);
                    return (
                        <AntdSplitter.Panel {...renderedProps} key={index}>
                            {child}
                        </AntdSplitter.Panel>
                    );
                }
            })}
        </AntdSplitter>
    );
};

Splitter.defaultProps = {
    layout: "horizontal",
};

export default Splitter;
