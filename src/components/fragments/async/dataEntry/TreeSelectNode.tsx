import React from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectNodeProps } from "props/shared/compound";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { Compound } from "../../Compound";

/** TreeSelect.TreeNode */
const TreeSelectNode = (props: TreeSelectNodeProps) => {
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <Compound
            component={AntdTreeSelect.TreeNode}
            dashProps={{
                ...resolved,
                key: props.nodeKey,
                title: renderDashSlotAtPath(resolved.title as React.ReactNode, ["title"]),
                icon: renderDashSlotAtPath(resolved.icon as React.ReactNode, ["icon"]),
            }}
            eventMode="none"
        />
    );
};

export default TreeSelectNode;
