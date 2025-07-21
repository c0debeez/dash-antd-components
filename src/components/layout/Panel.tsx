import React from "react";
import { PanelProps } from "props/layout";

/**
 * Panel
 */
const Panel = (props: PanelProps) => {
    const { children, collapsible, resizable, loading_state, ...others } = props; // eslint-disable-line
    return <>{children}</>;
};

Panel.defaultProps = {
    collapsible: false,
    resizable: true,
};

export default Panel;
