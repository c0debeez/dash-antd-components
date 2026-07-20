import React, { useCallback } from "react";
import AntdTabs from "antd/es/tabs";
import { TabsProps } from "props/navigation";
import { cleanAntdProps, normalizeItemSlots, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Tabs */
const Tabs = (props: TabsProps) => {
    const { children, items, loading_state, n_changes, n_clicks, n_edits, setProps } = props;
    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(
        items,
        ["label", "children", "icon", "closeIcon"],
        [...componentPath, "props", "items"]
    );
    const Component = AntdTabs as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (activeKey: string) => setProps?.({ activeKey, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );
    const onTabClick = useCallback(
        (clickedKey: string) => setProps?.({ clickedKey, n_clicks: (n_clicks || 0) + 1 }),
        [n_clicks, setProps]
    );
    const onEdit = useCallback(
        (editedKey: string | React.MouseEvent | React.KeyboardEvent, editAction: "add" | "remove") =>
            setProps?.({
                editAction,
                editedKey: typeof editedKey === "string" ? editedKey : undefined,
                n_edits: (n_edits || 0) + 1,
            }),
        [n_edits, setProps]
    );
    const tabBarExtraContent =
        props.tabBarExtraContent &&
        typeof props.tabBarExtraContent === "object" &&
        !Array.isArray(props.tabBarExtraContent) &&
        !("namespace" in props.tabBarExtraContent && "type" in props.tabBarExtraContent)
            ? {
                  left: renderDashSlotAtPath(props.tabBarExtraContent.left, [
                      ...componentPath,
                      "props",
                      "tabBarExtraContent",
                      "left",
                  ]),
                  right: renderDashSlotAtPath(props.tabBarExtraContent.right, [
                      ...componentPath,
                      "props",
                      "tabBarExtraContent",
                      "right",
                  ]),
              }
            : renderDashSlotAtPath(props.tabBarExtraContent as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "tabBarExtraContent",
              ]);

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            items={normalizedItems}
            tabBarExtraContent={tabBarExtraContent}
            onChange={onChange}
            onTabClick={onTabClick}
            onEdit={onEdit}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Tabs;
