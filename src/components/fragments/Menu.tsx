import React, { useCallback } from "react";
import AntdMenu from "antd/es/menu";
import { MenuProps } from "props/menu";
import { cleanAntdProps, normalizeMenuItems, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { findNavigationItem, navigateToLink } from "utils/links";

/** Menu */
const Menu = (props: MenuProps) => {
    const {
        children,
        loading_state,
        activeKey,
        n_clicks,
        n_open_changes,
        n_selects,
        onClick: jsOnClick,
        onSelect: jsOnSelect,
        onDeselect: jsOnDeselect,
        onOpenChange: jsOnOpenChange,
        popupContainer,
        setProps,
        ...antdProps
    } = props;
    void activeKey;
    const componentPath = getContextPath();
    const functionContext = { component: "Menu", id: antdProps.id, props };
    const resolvedProps = resolveProp(antdProps, functionContext) as typeof antdProps;
    const resolvedItems = resolvedProps.items;
    const items = normalizeMenuItems(resolvedItems, [...componentPath, "props", "items"]);
    const resolvedOnClick = resolveProp(jsOnClick, functionContext) as
        ((info: { key: string; domEvent: React.MouseEvent }) => void) | undefined;
    const resolvedOnSelect = resolveProp(jsOnSelect, functionContext) as
        ((info: { selectedKeys: string[] }) => void) | undefined;
    const resolvedOnDeselect = resolveProp(jsOnDeselect, functionContext) as
        ((info: { selectedKeys: string[] }) => void) | undefined;
    const resolvedOnOpenChange = resolveProp(jsOnOpenChange, functionContext) as
        ((openKeys: string[]) => void) | undefined;
    const Component = AntdMenu as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onClick = useCallback(
        (info: { key: string; domEvent: React.MouseEvent }) => {
            resolvedOnClick?.(info);
            setProps?.({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
            const item = findNavigationItem(resolvedItems, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [n_clicks, resolvedItems, resolvedOnClick, setProps]
    );
    const onSelect = useCallback(
        (info: { selectedKeys: string[] }) => {
            resolvedOnSelect?.(info);
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [n_selects, resolvedOnSelect, setProps]
    );
    const onDeselect = useCallback(
        (info: { selectedKeys: string[] }) => {
            resolvedOnDeselect?.(info);
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [n_selects, resolvedOnDeselect, setProps]
    );
    const onOpenChange = useCallback(
        (openKeys: string[]) => {
            resolvedOnOpenChange?.(openKeys);
            setProps?.({ openKeys, n_open_changes: (n_open_changes || 0) + 1 });
        },
        [n_open_changes, resolvedOnOpenChange, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(resolvedProps as unknown as Record<string, unknown>)}
            items={items}
            onClick={onClick}
            onSelect={onSelect}
            onDeselect={onDeselect}
            onOpenChange={onOpenChange}
            getPopupContainer={
                popupContainer ? () => document.querySelector(popupContainer) as HTMLElement : () => document.body
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Menu;
