import React, { useMemo, useRef } from "react";
import AntdTree from "antd/es/tree";
import { TreeProps } from "props/dataDisplay";
import { normalizeItemSlots, renderDashSlotAtPath, resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

export const useTreeProps = (props: TreeProps): React.ComponentProps<typeof AntdTree> => {
    const {
        checkable,
        checkedKeys,
        expandedKeys,
        loadingIcon,
        loadData: loadDataProp,
        loadedKeys,
        n_checks,
        n_drops,
        n_expands,
        n_loads,
        n_right_clicks,
        n_selects,
        selectedKeys,
        setProps,
        showLine,
        treeData,
    } = props;
    const componentPath = getContextPath();
    const requestedLoadKeys = useRef(new Set<React.Key>());
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.loadingIcon;
    delete resolved.loadData;
    const resolvedLoadData = resolveProp(loadDataProp, { props });
    const normalizedTreeData = useMemo(() => {
        const functionData = resolveProp(treeData, { props });
        return normalizeItemSlots(
            functionData,
            ["title", "icon", "switcherIcon"],
            [...componentPath, "props", "treeData"]
        );
    }, [componentPath, props, treeData]);
    const resolvedTitleRender = resolved.titleRender;
    const titleRender =
        typeof resolvedTitleRender === "function"
            ? (node: unknown) =>
                  renderDashSlotAtPath(resolvedTitleRender(node), [
                      ...componentPath,
                      "props",
                      "titleRender",
                      (node as { key?: unknown })?.key ?? "node",
                  ])
            : resolvedTitleRender;
    const resolvedSwitcherIcon = resolved.switcherIcon;
    const normalizedSwitcherIcon =
        typeof resolvedSwitcherIcon === "function"
            ? (nodeProps: unknown) =>
                  renderDashSlotAtPath(resolvedSwitcherIcon(nodeProps), [
                      ...componentPath,
                      "props",
                      "switcherIcon",
                  ])
            : renderDashSlotAtPath(resolvedSwitcherIcon as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "switcherIcon",
              ]);

    return {
        ...(resolved as React.ComponentProps<typeof AntdTree>),
        treeData: normalizedTreeData as React.ComponentProps<typeof AntdTree>["treeData"],
        checkable: renderDashSlotAtPath(checkable as React.ReactNode, [
            ...componentPath,
            "props",
            "checkable",
        ]) as React.ComponentProps<typeof AntdTree>["checkable"],
        icon: renderDashSlotAtPath(resolved.icon as React.ReactNode, [
            ...componentPath,
            "props",
            "icon",
        ]) as React.ComponentProps<typeof AntdTree>["icon"],
        showLine: (showLine && typeof showLine === "object"
            ? {
                  ...showLine,
                  showLeafIcon: renderDashSlotAtPath(
                      (resolveProp(showLine.showLeafIcon, { props }) ?? showLine.showLeafIcon) as React.ReactNode,
                      [...componentPath, "props", "showLine", "showLeafIcon"]
                  ),
              }
            : showLine) as React.ComponentProps<typeof AntdTree>["showLine"],
        switcherIcon: normalizedSwitcherIcon as React.ComponentProps<typeof AntdTree>["switcherIcon"],
        switcherLoadingIcon: renderDashSlotAtPath(resolveProp(loadingIcon, { props }) as React.ReactNode, [
            ...componentPath,
            "props",
            "loadingIcon",
        ]),
        titleRender: titleRender as React.ComponentProps<typeof AntdTree>["titleRender"],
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
        loadData:
            resolvedLoadData === undefined
                ? undefined
                : async (node) => {
                      if (requestedLoadKeys.current.has(node.key)) {
                          return;
                      }
                      requestedLoadKeys.current.add(node.key);
                      if (typeof resolvedLoadData === "function") {
                          try {
                              await resolvedLoadData(node);
                          } catch (error) {
                              requestedLoadKeys.current.delete(node.key);
                              throw error;
                          }
                      }
                      setProps?.({
                          loadedNode: sanitizeForDash(node),
                          eventKey: node?.key,
                          eventType: "load",
                          n_loads: (n_loads || 0) + 1,
                      });
                  },
        onLoad: (keys, info) =>
            setProps?.({
                loadedKeys: keys,
                eventKey: info.node?.key,
                eventType: "load",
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
