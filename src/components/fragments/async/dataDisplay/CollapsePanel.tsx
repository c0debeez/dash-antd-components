import React from "react";
import AntdCollapse from "antd/es/collapse";
import { CollapsePanelProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Collapse.Panel */
const CollapsePanel = (props: CollapsePanelProps) => (
    <Compound component={AntdCollapse.Panel} dashProps={props} eventMode="none" />
);

export default CollapsePanel;
