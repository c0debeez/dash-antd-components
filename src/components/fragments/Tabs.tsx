import React, { useCallback, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import AntdDropdown from "antd/es/dropdown";
import AntdTabs from "antd/es/tabs";
import theme from "antd/es/theme";
import { TabsProps } from "props/navigation";
import { cleanAntdProps, normalizeItemSlots, normalizeMenuItems, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

const DASH_ONLY_PROPS = [
    "clickedKey",
    "editAction",
    "editedKey",
    "scrollDirection",
    "contextTabKey",
    "contextMenuKey",
] as const;

type TabHeader = React.ReactElement<React.HTMLAttributes<HTMLDivElement>>;
type TabBar = React.ComponentType<Record<string, unknown>>;
type DropdownMenu = NonNullable<React.ComponentProps<typeof AntdDropdown>["menu"]>;
type ContextTarget = { key: string; x: number; y: number; focus: HTMLElement | null };

const TabBarContext = React.createContext<{
    TabBar: TabBar;
    decorate: (node: TabHeader) => TabHeader;
} | null>(null);

const InteractiveTabBar = React.forwardRef<unknown, Record<string, unknown>>((props, ref) => {
    const context = React.useContext(TabBarContext);
    if (!context) return null;
    const { TabBar, decorate } = context;
    const wrap = props.children as ((node: TabHeader) => React.ReactNode) | undefined;
    return (
        <TabBar {...props} ref={ref}>
            {(node: TabHeader) => {
                const header = decorate(node);
                return typeof wrap === "function" ? wrap(header) : header;
            }}
        </TabBar>
    );
});
InteractiveTabBar.displayName = "InteractiveTabBar";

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
        middleClickClose,
        contextMenu,
        n_context_menu_clicks,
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
    const [contextTarget, setContextTarget] = useState<ContextTarget | null>(null);
    const menuClicks = useRef(n_context_menu_clicks ?? 0);
    useEffect(() => {
        menuClicks.current = Math.max(menuClicks.current, n_context_menu_clicks ?? 0);
    }, [n_context_menu_clicks]);
    const hasContextMenu = Boolean(contextMenu?.items?.length) && !antdProps.hidden;
    const middleCloseEnabled = Boolean(middleClickClose) && antdProps.type === "editable-card";
    const decorateTab = (node: TabHeader): TabHeader => {
        // The renderTabBar callback receives the keyed React header, before it becomes a DOM node.
        const item = items?.find(({ key }) => key === node.key);
        if (!item || item.disabled) return node;
        const removable =
            middleCloseEnabled &&
            item.closable !== false &&
            (item.closable === true || (item.closeIcon !== false && item.closeIcon !== null));
        return React.cloneElement(node, {
            ...(removable && {
                onMouseDownCapture: (event: React.MouseEvent<HTMLDivElement>) => {
                    node.props.onMouseDownCapture?.(event);
                    if (event.button === 1) event.preventDefault();
                },
                onAuxClick: (event: React.MouseEvent<HTMLDivElement>) => {
                    node.props.onAuxClick?.(event);
                    if (event.defaultPrevented || event.button !== 1) return;
                    event.preventDefault();
                    event.stopPropagation();
                    onEdit(item.key, "remove");
                },
            }),
            ...(hasContextMenu && {
                onContextMenu: (event: React.MouseEvent<HTMLDivElement>) => {
                    node.props.onContextMenu?.(event);
                    if (event.defaultPrevented) return;
                    event.preventDefault();
                    event.stopPropagation();
                    const focus = event.currentTarget.querySelector<HTMLElement>('[role="tab"]');
                    setContextTarget({ key: item.key, x: event.clientX, y: event.clientY, focus });
                },
                onKeyDownCapture: (event: React.KeyboardEvent<HTMLDivElement>) => {
                    node.props.onKeyDownCapture?.(event);
                    if (
                        event.defaultPrevented ||
                        !(event.key === "ContextMenu" || (event.shiftKey && event.key === "F10"))
                    ) {
                        return;
                    }
                    event.preventDefault();
                    event.stopPropagation();
                    const focus = event.target instanceof HTMLElement ? event.target : event.currentTarget;
                    const { left, bottom } = focus.getBoundingClientRect();
                    setContextTarget({ key: item.key, x: left, y: bottom, focus });
                },
            }),
        });
    };
    const validContextTarget =
        hasContextMenu && items?.some((item) => item.key === contextTarget?.key && !item.disabled)
            ? contextTarget
            : null;
    useEffect(() => {
        if (contextTarget && !validContextTarget) setContextTarget(null);
    }, [contextTarget, validContextTarget]);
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
        ((tabBarProps: Record<string, unknown>, DefaultTabBar: TabBar) => React.ReactNode) | undefined;
    const enhancedTabBar = hasContextMenu || middleCloseEnabled;
    const renderTabBarHandler = (tabBarProps: Record<string, unknown>, DefaultTabBar: TabBar) => {
        const Bar = enhancedTabBar ? InteractiveTabBar : DefaultTabBar;
        const bar =
            typeof resolvedRenderTabBar === "function" ? (
                renderDashSlotAtPath(resolvedRenderTabBar(tabBarProps, Bar), [
                    ...componentPath,
                    "props",
                    "renderTabBar",
                ])
            ) : (
                <Bar {...tabBarProps} />
            );
        return enhancedTabBar ? (
            <TabBarContext.Provider value={{ TabBar: DefaultTabBar, decorate: decorateTab }}>
                {bar}
            </TabBarContext.Provider>
        ) : (
            bar
        );
    };

    const contextDropdown =
        hasContextMenu &&
        typeof document !== "undefined" &&
        createPortal(
            <AntdDropdown
                autoFocus
                destroyOnHidden
                menu={{
                    items: normalizeMenuItems(contextMenu?.items, [
                        ...componentPath,
                        "props",
                        "contextMenu",
                        "items",
                    ]) as DropdownMenu["items"],
                    onClick: ({ key }) => {
                        if (!validContextTarget) return;
                        menuClicks.current += 1;
                        setProps?.({
                            contextTabKey: validContextTarget.key,
                            contextMenuKey: key,
                            n_context_menu_clicks: menuClicks.current,
                        });
                        setContextTarget(null);
                        validContextTarget.focus?.focus({ preventScroll: true });
                    },
                }}
                open={Boolean(validContextTarget)}
                onOpenChange={(open) => {
                    if (!open) setContextTarget(null);
                }}
                trigger={["click"]}
                popupRender={(menu) => (
                    <div
                        onKeyDownCapture={(event) => {
                            if (event.key !== "Escape" || !validContextTarget) return;
                            event.preventDefault();
                            event.stopPropagation();
                            setContextTarget(null);
                            validContextTarget.focus?.focus({ preventScroll: true });
                        }}
                    >
                        {menu}
                    </div>
                )}
            >
                <span
                    aria-hidden
                    tabIndex={-1}
                    onFocus={() => contextTarget?.focus?.focus({ preventScroll: true })}
                    style={{
                        position: "fixed",
                        left: validContextTarget?.x ?? 0,
                        top: validContextTarget?.y ?? 0,
                        width: 1,
                        height: 1,
                        pointerEvents: "none",
                    }}
                />
            </AntdDropdown>,
            document.body
        );

    return (
        <>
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
                renderTabBar={
                    enhancedTabBar || typeof resolvedRenderTabBar === "function" ? renderTabBarHandler : undefined
                }
                classNames={resolveProp(classNames, functionContext)}
                styles={resolveProp(styles, functionContext)}
                onChange={onChange}
                onTabClick={onTabClick}
                onEdit={onEdit}
                onTabScroll={onTabScroll}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
            ></Component>
            {contextDropdown}
        </>
    );
};

export default Tabs;
