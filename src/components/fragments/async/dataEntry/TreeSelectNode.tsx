import React from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectNodeProps } from "props/compound";
import { Compound } from "../../Compound";
/** TreeSelect.TreeNode */
const TreeSelectNode = (props: TreeSelectNodeProps) => (
    <Compound
        component={AntdTreeSelect.TreeNode}
        dashProps={{ ...props, key: props.nodeKey ?? props.key }}
        eventMode="none"
    />
);
export default TreeSelectNode;
