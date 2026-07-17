import React from "react";
import AntdTree from "antd/es/tree";
import { TreeNodeProps } from "props/compound";
import { Compound } from "../../Compound";
/** Tree.TreeNode */
const TreeNode = (props: TreeNodeProps) => (
    <Compound
        component={AntdTree.TreeNode}
        dashProps={{ ...props, key: props.nodeKey ?? props.key }}
        eventMode="none"
    />
);
export default TreeNode;
