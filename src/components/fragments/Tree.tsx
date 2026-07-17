import React, { useMemo } from "react";
import AntdTree from "antd/es/tree";
import { TreeProps } from "props/dataDisplay";
import { normalizeItemSlots, resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

export const useTreeProps = (props: TreeProps): React.ComponentProps<typeof AntdTree> => {
    const {
        checkedKeys,
        expandedKeys,
        loadedKeys,
        n_checks,
        n_drops,
        n_expands,
        n_loads,
        n_right_clicks,
        n_selects,
        selectedKeys,
        setProps,
        treeData,
    } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const normalizedTreeData = useMemo(() => {
        const functionData = resolveProp(treeData, { props });
        return normalizeItemSlots(
            functionData,
            ["title", "icon", "switcherIcon"],
            [...componentPath, "props", "treeData"]
        );
    }, [componentPath, props, treeData]);

    return {
        ...(resolved as React.ComponentProps<typeof AntdTree>),
        treeData: normalizedTreeData as React.ComponentProps<typeof AntdTree>["treeData"],
        selectedKeys,
        checkedKeys,
        expandedKeys,
        loadedKeys,
        onSelect: (keys, info) =>
            setProps?.({
                selectedKeys: keys,
                selectedNodes: sanitizeForDash(info.selectedNodes),
                eventKey: info.node?.key,
                eventType: "select",
                n_selects: (n_selects || 0) + 1,
            }),
        onCheck: (keys, info) =>
            setProps?.({
                checkedKeys: sanitizeForDash(keys),
                checkedNodes: sanitizeForDash(info.checkedNodes),
                halfCheckedKeys: sanitizeForDash(info.halfCheckedKeys),
                eventKey: info.node?.key,
                eventType: "check",
                n_checks: (n_checks || 0) + 1,
            }),
        onExpand: (keys, info) =>
            setProps?.({
                expandedKeys: keys,
                eventKey: info.node?.key,
                eventType: info.expanded ? "expand" : "collapse",
                n_expands: (n_expands || 0) + 1,
            }),
        onLoad: (keys, info) =>
            setProps?.({
                loadedKeys: keys,
                eventKey: info.node?.key,
                eventType: "load",
                n_loads: (n_loads || 0) + 1,
            }),
        onRightClick: (info) =>
            setProps?.({
                eventKey: info.node?.key,
                eventType: "rightClick",
                n_right_clicks: (n_right_clicks || 0) + 1,
            }),
        onDrop: (info) =>
            setProps?.({
                eventKey: info.node?.key,
                eventType: "drop",
                dropInfo: sanitizeForDash(info),
                n_drops: (n_drops || 0) + 1,
            }),
    };
};

/** Tree */
const Tree = (props: TreeProps) => (
    <AntdTree {...useTreeProps(props)} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
);

export default Tree;
