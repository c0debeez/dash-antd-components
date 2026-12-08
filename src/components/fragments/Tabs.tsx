import React, { useCallback, useEffect, useRef } from "react";
import AntdTabs from "antd/es/tabs";
import theme from "antd/es/theme";
import { TabsProps } from "props/navigation";
import { cleanAntdProps, normalizeItemSlots, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

const DASH_ONLY_PROPS = ["clickedKey", "editAction", "editedKey", "scrollDirection"] as const;

const cleanTabsProps = (props: Record<string, unknown>) => {
    const cleaned = cleanAntdProps(props);
    DASH_ONLY_PROPS.forEach((prop) => delete cleaned[prop]);
    return cleaned;
};

/** Tabs */
const Tabs = (props: TabsProps) => {
    const { token } = theme.useToken();
    const {
        items,
        addIcon,
        removeIcon,
        moreIcon,
        more,
        tabBarExtraContent: rawTabBarExtraContent,
        indicator,
        renderTabBar,
        classNames,
        styles,
        activeKey,
        defaultActiveKey,
        loading_state,
        n_clicks,
        n_edit,
        setProps,
        ...antdProps
    } = props;
    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(
        items,
        ["label", "children", "icon", "closeIcon"],
        [...componentPath, "props", "items"]
    );
    const Component = AntdTabs as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const effectiveActiveKey = activeKey ?? defaultActiveKey;
    useEffect(() => {
        if (activeKey === undefined && defaultActiveKey !== undefined) {
            setProps?.({ activeKey: defaultActiveKey });
        }
    }, [activeKey, defaultActiveKey, setProps]);
    const onChange = useCallback((activeKey: string) => setProps?.({ activeKey }), [setProps]);
    const onTabClick = useCallback(
        (clickedKey: string) => setProps?.({ clickedKey, n_clicks: (n_clicks || 0) + 1 }),
        [n_clicks, setProps]
    );
    const edits = useRef(n_edit ?? 0);
    useEffect(() => {
        edits.current = Math.max(edits.current, n_edit ?? 0);
    }, [n_edit]);
    const onEdit = useCallback(
        (editedKey: string | React.MouseEvent | React.KeyboardEvent, editAction: "add" | "remove") => {
            edits.current += 1;
            setProps?.({
                n_edit: edits.current,
                editAction,
                editedKey: typeof editedKey === "string" ? editedKey : null,
            });
        },
        [setProps]
    );
    const onTabScroll = useCallback(
        ({ direction }: { direction: "left" | "right" | "top" | "bottom" }) =>
            setProps?.({ scrollDirection: direction }),
        [setProps]
    );
    const tabBarExtraContent =
        isPlainObject(rawTabBarExtraContent) &&
        !("namespace" in rawTabBarExtraContent && "type" in rawTabBarExtraContent)
            ? {
                  left: renderDashSlotAtPath(rawTabBarExtraContent.left as React.ReactNode, [
                      ...componentPath,
                      "props",
                      "tabBarExtraContent",
                      "left",
                  ]),
                  right: renderDashSlotAtPath(rawTabBarExtraContent.right as React.ReactNode, [
                      ...componentPath,
                      "props",
                      "tabBarExtraContent",
                      "right",
                  ]),
              }
            : renderDashSlotAtPath(rawTabBarExtraContent as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "tabBarExtraContent",
              ]);
    const functionContext = {
        component: "Tabs",
        id: antdProps.id,
        props: { ...antdProps, activeKey, defaultActiveKey, items },
        token,
    };
    const resolvedMore = {
        ...(resolveProp(more, functionContext) as TabsProps["more"]),
        ...(more && "icon" in more
            ? { icon: renderDashSlotAtPath(more.icon, [...componentPath, "props", "more", "icon"]) }
            : {}),
        onOpenChange: (open: boolean) => setProps?.({ more: { ...more, open } }),
    };
    const resolvedRenderTabBar = resolveProp(renderTabBar, functionContext) as
        ((tabBarProps: unknown, DefaultTabBar: React.ComponentType<object>) => React.ReactNode) | undefined;
    const componentPathRef = useRef(componentPath);
    componentPathRef.current = componentPath;
    const renderTabBarRef = useRef(resolvedRenderTabBar);
    renderTabBarRef.current = resolvedRenderTabBar;
    const renderTabBarHandler = useCallback((tabBarProps: unknown, DefaultTabBar: React.ComponentType<object>) => {
        const renderer = renderTabBarRef.current;
        if (typeof renderer !== "function") return undefined;
        return renderDashSlotAtPath(renderer(tabBarProps, DefaultTabBar), [
            ...componentPathRef.current,
            "props",
            "renderTabBar",
        ]);
    }, []);

    return (
        <Component
            {...cleanTabsProps(antdProps as unknown as Record<string, unknown>)}
            activeKey={effectiveActiveKey}
            items={normalizedItems}
            addIcon={renderDashSlotAtPath(addIcon, [...componentPath, "props", "addIcon"])}
            removeIcon={renderDashSlotAtPath(removeIcon, [...componentPath, "props", "removeIcon"])}
            moreIcon={renderDashSlotAtPath(moreIcon, [...componentPath, "props", "moreIcon"])}
            more={resolvedMore}
            tabBarExtraContent={tabBarExtraContent}
            indicator={resolveProp(indicator, functionContext)}
            renderTabBar={typeof resolvedRenderTabBar === "function" ? renderTabBarHandler : undefined}
            classNames={resolveProp(classNames, functionContext)}
            styles={resolveProp(styles, functionContext)}
            onChange={onChange}
            onTabClick={onTabClick}
            onEdit={onEdit}
            onTabScroll={onTabScroll}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        ></Component>
    );
};

export default Tabs;
