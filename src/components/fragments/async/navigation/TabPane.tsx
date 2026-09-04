import React from "react";
import AntdTabs from "antd/es/tabs";
import { TabPaneProps } from "props/shared/compound";
import { Compound } from "../../Compound";

const TabPane = (props: TabPaneProps) => <Compound component={AntdTabs.TabPane} dashProps={props} eventMode="none" />;

export default TabPane;
