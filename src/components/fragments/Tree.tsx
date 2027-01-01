import React, { useEffect, useLayoutEffect, useMemo, useRef } from "react";
import AntdTree from "antd/es/tree";
import { TreeProps } from "props/dataDisplay/Tree";
import { renderDashSlotAtPath, resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

const normalizeTreeNodes = (
    items: unknown,
    childrenField: string,
    basePath: unknown[],
    context: Record<string, unknown>
): unknown => {
    if (!Array.isArray(items)) {
        return items;
    }

    return items.map((item, index) => {
        if (!isPlainObject(item)) {
            return item;
        }

        const normalized: Record<string, unknown> = { ...item };
        delete normalized.onClick;

        (["title", "icon", "switcherIcon"] as const).forEach((field) => {
            if (!Object.prototype.hasOwnProperty.call(item, field)) return;
            const rawValue = item[field];
            if (rawValue == null || typeof rawValue === "string" || typeof rawValue === "number") return;
            const value = field === "icon" || field === "switcherIcon" ? resolveProp(rawValue, context) : rawValue;
            normalized[field] =
                typeof value === "function"
                    ? (...args: unknown[]) => renderDashSlotAtPath(value(...args))
                    : renderDashSlotAtPath(value as React.ReactNode, [...basePath, index, field]);
        });

        if (Array.isArray(item[childrenField])) {
            normalized[childrenField] = normalizeTreeNodes(
                item[childrenField],
                childrenField,
                [...basePath, index, childrenField],
                context
            );
        }

        return normalized;
    });
};

export const useTreeProps = (props: TreeProps): React.ComponentProps<typeof AntdTree> => {
    const { checkable, loadData: loadDataProp, setProps, showLine, switcherLoadingIcon, treeData } = props;
    const componentPath = getContextPath();
    const requestedLoadKeys = useRef(new Set<React.Key>());
    const { icon, ...resolved } = resolveAntdProps(
        { ...props, treeData: undefined } as unknown as Record<string, unknown>,
        componentPath
    );
    delete resolved.eventData;
    delete resolved.loadData;
    delete resolved.scrollTo;
    const resolvedLoadData = resolveProp(loadDataProp, { props });
    const childrenField = typeof props.fieldNames?.children === "string" ? props.fieldNames.children : "children";
    const latestProps = useRef(props);
    latestProps.current = props;
    const context = useMemo(
        () => ({
            get props() {
                return latestProps.current;
            },
        }),
        []
    );
    const normalizedTreeData = useMemo(
        () => normalizeTreeNodes(treeData, childrenField, [...componentPath, "props", "treeData"], context),
        [childrenField, componentPath, context, treeData]
    );
    useEffect(() => {
        requestedLoadKeys.current = new Set(Array.isArray(props.loadedKeys) ? (props.loadedKeys as React.Key[]) : []);
    }, [props.loadedKeys, treeData]);
    const resolvedTitleRender = resolved.titleRender;
    const titleRender =
        typeof resolvedTitleRender === "function"
            ? (node: unknown) => renderDashSlotAtPath(resolvedTitleRender(node))
            : resolvedTitleRender;
    const resolvedSwitcherIcon = resolved.switcherIcon;
    const normalizedSwitcherIcon =
        typeof resolvedSwitcherIcon === "function"
            ? (nodeProps: unknown) => renderDashSlotAtPath(resolvedSwitcherIcon(nodeProps))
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
        ...(icon === undefined
            ? {}
            : {
                  icon: renderDashSlotAtPath(icon as React.ReactNode, [
                      ...componentPath,
                      "props",
                      "icon",
                  ]) as React.ComponentProps<typeof AntdTree>["icon"],
              }),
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
        switcherLoadingIcon: renderDashSlotAtPath(resolveProp(switcherLoadingIcon, { props }) as React.ReactNode, [
            ...componentPath,
            "props",
            "switcherLoadingIcon",
        ]),
        titleRender: titleRender as React.ComponentProps<typeof AntdTree>["titleRender"],
        onSelect: (keys, info) =>
            setProps?.({
                selectedKeys: keys,
                ...(props.eventData?.selectedNodes !== false && { selectedNodes: sanitizeForDash(info.selectedNodes) }),
                eventKey: info.node?.key,
                eventType: "select",
            }),
        onCheck: (keys, info) =>
            setProps?.({
                checkedKeys: sanitizeForDash(keys),
                ...(props.eventData?.checkedNodes !== false && { checkedNodes: sanitizeForDash(info.checkedNodes) }),
                halfCheckedKeys: sanitizeForDash(info.halfCheckedKeys),
                eventKey: info.node?.key,
                eventType: "check",
            }),
        onExpand: (keys, info) => setProps?.({ expandedKeys: keys, eventKey: info.node?.key, eventType: "expand" }),
        loadData:
            resolvedLoadData !== true && typeof resolvedLoadData !== "function"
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
                      setProps?.({ loadedNode: sanitizeForDash(node), eventKey: node.key, eventType: "load" });
                  },
        onLoad: (keys, info) => setProps?.({ loadedKeys: keys, eventKey: info.node?.key, eventType: "load" }),
        onRightClick: (info) => setProps?.({ eventKey: info.node?.key, eventType: "rightClick" }),
        onDrop: (info) => setProps?.({ eventKey: info.node?.key, eventType: "drop", dropInfo: sanitizeForDash(info) }),
    };
};

export const useTreeScroll = (scrollTo: TreeProps["scrollTo"]) => {
    const ref = useRef<React.ElementRef<typeof AntdTree>>(null);
    useLayoutEffect(() => {
        if (!scrollTo) return;
        const { key, align, offset } = scrollTo;
        // The virtual list copies newly expanded nodes into its own render state.
        const frame = requestAnimationFrame(() => ref.current?.scrollTo({ key, align, offset }));
        return () => cancelAnimationFrame(frame);
    }, [scrollTo]);
    return ref;
};

/** Tree */
const Tree = ({ directory, expandAction, ...props }: TreeProps) => {
    const ref = useTreeScroll(props.scrollTo);
    const treeProps = useTreeProps(props);
    const shared = { ...treeProps, ref, "data-dash-is-loading": getLoadingState(props.loading_state) || undefined };
    return directory ? <AntdTree.DirectoryTree {...shared} expandAction={expandAction} /> : <AntdTree {...shared} />;
};

export default Tree;
