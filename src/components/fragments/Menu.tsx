import React, { useCallback } from "react";
import AntdMenu from "antd/es/menu";
import { MenuProps } from "props/navigation/Menu";
import { cleanAntdProps, normalizeMenuItems, renderDashSlotAtPath, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { findNavigationItem, navigateToLink } from "utils/links";

/** Menu */
const Menu = (props: MenuProps) => {
    const { loading_state, activeKey, n_clicks, popupContainer, setProps, ...antdProps } = props;
    void activeKey;
    const componentPath = getContextPath();
    const functionContext = { component: "Menu", id: antdProps.id, props };
    const resolvedProps = resolveProp(antdProps, functionContext) as typeof antdProps;
    const resolvedItems = resolvedProps.items;
    const items = normalizeMenuItems(resolvedItems, [...componentPath, "props", "items"]);
    const resolvedPopupRender = resolvedProps.popupRender;
    const popupRenderer = resolvedPopupRender as unknown as ((menu: React.ReactNode) => React.ReactNode) | undefined;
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
            setProps?.({ openKeys });
        },
        [setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(resolvedProps as unknown as Record<string, unknown>)}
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
                    ? (menu: React.ReactNode) =>
                          renderDashSlotAtPath(popupRenderer(menu), [...componentPath, "props", "popupRender"])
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
