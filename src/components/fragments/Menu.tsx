import React, { useCallback, useContext, useEffect, useState } from "react";
import AntdMenu from "antd/es/menu";
import { SiderContext } from "antd/es/layout/Sider";
import { MenuProps } from "props/navigation/Menu";
import { cleanAntdProps, normalizeMenuItems, renderDashSlotAtPath, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { findNavigationItem, navigateToLink } from "utils/links";

type PopupRenderer = NonNullable<React.ComponentProps<typeof AntdMenu>["popupRender"]>;

/** Menu */
const Menu = (props: MenuProps) => {
    const { loading_state, activeKey, n_clicks, popupContainer, setProps, ...antdProps } = props;
    void activeKey;
    const { siderCollapsed } = useContext(SiderContext);
    const collapsed = props.inlineCollapsed ?? siderCollapsed;
    const persistentInline = Boolean(props.persistence) && props.mode === "inline";
    const [popupOpenKeys, setPopupOpenKeys] = useState<string[]>([]);
    useEffect(() => setPopupOpenKeys([]), [collapsed]);
    const componentPath = getContextPath();
    const functionContext = { component: "Menu", id: antdProps.id, props };
    const resolvedProps = resolveProp(antdProps, functionContext) as typeof antdProps;
    const resolvedItems = resolvedProps.items;
    const items = normalizeMenuItems(resolvedItems, [...componentPath, "props", "items"]);
    const resolvedPopupRender = resolvedProps.popupRender;
    const popupRenderer = resolvedPopupRender as unknown as PopupRenderer | undefined;
    const Component = AntdMenu as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onClick = useCallback(
        (info: { key: string; domEvent: React.MouseEvent }) => {
            setProps?.({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
            const item = findNavigationItem(resolvedItems, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [n_clicks, resolvedItems, setProps]
    );
    const onSelect = useCallback(
        (info: { selectedKeys: string[] }) => {
            setProps?.({ selectedKeys: info.selectedKeys });
        },
        [setProps]
    );
    const onDeselect = useCallback(
        (info: { selectedKeys: string[] }) => {
            setProps?.({ selectedKeys: info.selectedKeys });
        },
        [setProps]
    );
    const onOpenChange = useCallback(
        (openKeys: string[]) => {
            // Collapsed-menu popups are transient, not the persisted inline groups.
            if (persistentInline && collapsed) {
                setPopupOpenKeys(openKeys);
                return;
            }
            setProps?.({ openKeys });
        },
        [setProps, persistentInline, collapsed]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(resolvedProps as unknown as Record<string, unknown>)}
            {...(persistentInline && collapsed ? { openKeys: popupOpenKeys } : {})}
            items={items}
            itemIcon={
                typeof resolvedProps.itemIcon === "function"
                    ? resolvedProps.itemIcon
                    : renderDashSlotAtPath(resolvedProps.itemIcon as React.ReactNode, [
                          ...componentPath,
                          "props",
                          "itemIcon",
                      ])
            }
            expandIcon={
                typeof resolvedProps.expandIcon === "function"
                    ? resolvedProps.expandIcon
                    : renderDashSlotAtPath(resolvedProps.expandIcon as React.ReactNode, [
                          ...componentPath,
                          "props",
                          "expandIcon",
                      ])
            }
            onClick={onClick}
            onSelect={onSelect}
            onDeselect={onDeselect}
            onOpenChange={onOpenChange}
            popupRender={
                typeof popupRenderer === "function"
                    ? (...args: Parameters<PopupRenderer>) => {
                          const popup = popupRenderer(...args);
                          return renderDashSlotAtPath(popup === undefined ? args[0] : popup, [
                              ...componentPath,
                              "props",
                              "popupRender",
                          ]);
                      }
                    : resolvedPopupRender
            }
            getPopupContainer={
                popupContainer ? () => document.querySelector(popupContainer) as HTMLElement : () => document.body
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Menu;
