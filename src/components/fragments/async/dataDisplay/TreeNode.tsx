import React from "react";
import AntdTree from "antd/es/tree";
import { TreeNodeProps } from "props/shared/compound";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { Compound } from "../../Compound";
/** Tree.TreeNode */
const TreeNode = (props: TreeNodeProps) => {
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <Compound
            component={AntdTree.TreeNode}
            dashProps={{
                ...resolved,
                key: props.nodeKey ?? props.key,
                title: renderDashSlotAtPath(resolved.title as React.ReactNode, ["title"]),
                icon: renderDashSlotAtPath(resolved.icon as React.ReactNode, ["icon"]),
            }}
            eventMode="none"
        />
    );
};
export default TreeNode;
