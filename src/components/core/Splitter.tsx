import React from "react";
import { Splitter as AntdSplitter } from "antd";
import { SplitterProps } from "../../props/layout";
import { renderDashComponents } from "dash-extensions-js";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** Splitter */
const Splitter = ({ children, orientation = "horizontal", loading_state, ...others }: SplitterProps) => {
    return (
        <AntdSplitter
            orientation={orientation}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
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

export default Splitter;
