import React from "react";
import { PanelProps } from "props/layout";

/**
 * Panel
 */
const Panel = ({ children, collapsible = false, resizable = true, loading_state, ...others }: PanelProps) => {
    return <>{children}</>;
};

export default Panel;
