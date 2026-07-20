import React, { useCallback } from "react";
import AntdMenu from "antd/es/menu";
import { MenuProps } from "props/menu";
import { cleanAntdProps, normalizeMenuItems, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { findNavigationItem, navigateToLink } from "utils/links";

/** Menu */
const Menu = (props: MenuProps) => {
    const { children, loading_state, activeKey, n_clicks, n_open_changes, n_selects, setProps, ...antdProps } = props;
    void activeKey;
    const componentPath = getContextPath();
    const items = normalizeMenuItems(props.items, [...componentPath, "props", "items"]);
    const Component = AntdMenu as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onClick = useCallback(
        (info: { key: string; domEvent: React.MouseEvent }) => {
            setProps?.({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
            const item = findNavigationItem(props.items, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [n_clicks, props.items, setProps]
    );
    const onSelect = useCallback(
        (info: { selectedKeys: string[] }) =>
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 }),
        [n_selects, setProps]
    );
    const onDeselect = useCallback(
        (info: { selectedKeys: string[] }) =>
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 }),
        [n_selects, setProps]
    );
    const onOpenChange = useCallback(
        (openKeys: string[]) => setProps?.({ openKeys, n_open_changes: (n_open_changes || 0) + 1 }),
        [n_open_changes, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            items={items}
            onClick={onClick}
            onSelect={onSelect}
            onDeselect={onDeselect}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Menu;
