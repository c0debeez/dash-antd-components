import React from "react";
import AntdTabs from "antd/es/tabs";
import { TabPaneProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Tabs.TabPane */
const TabPane = (props: TabPaneProps) => <Compound component={AntdTabs.TabPane} dashProps={props} eventMode="none" />;

export default TabPane;
