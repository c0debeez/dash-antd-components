import React, { useCallback } from "react";
import AntdDropdown from "antd/es/dropdown";
import { DropdownProps } from "props/dropdown";
import { normalizeMenuItems, renderDashSlotAtPath, renderRefableChild, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { findNavigationItem, navigateToLink } from "utils/links";

/** Dropdown */
const Dropdown = ({
    arrow = false,
    autoAdjustOverflow = true,
    autoFocus = false,
    children,
    destroyOnHidden = false,
    popupRender,
    open,
    placement = "bottomLeft",
    popupContainer,
    selectedKeys,
    activeKey,
    menu,
    trigger = ["hover"],
    mouseEnterDelay = 0.15,
    mouseLeaveDelay = 0.1,
    n_clicks,
    n_open_changes,
    n_selects,
    loading_state,
    setProps,
    ...others
}: DropdownProps) => {
    void activeKey;

    const componentPath = getContextPath();
    const onOpenChange = useCallback(
        (open: boolean) => setProps?.({ open, n_open_changes: (n_open_changes || 0) + 1 }),
        [n_open_changes, setProps]
    );
    const onClick = useCallback(
        (info: { key: React.Key; domEvent: React.MouseEvent }) => {
            setProps?.({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
            const item = findNavigationItem(menu?.items, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [menu?.items, n_clicks, setProps]
    );
    const onSelect = useCallback(
        (info) => {
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [n_selects, setProps]
    );
    const onDeselect = useCallback(
        (info) => {
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [n_selects, setProps]
    );
    return withDefaultConfigProvider(
        <AntdDropdown
            menu={{
                forceSubMenuRender: menu?.forceSubMenuRender || false,
                inlineIndent: menu?.inlineIndent || 24,
                multiple: menu?.multiple || false,
                selectable: menu?.selectable ?? false,
                selectedKeys,
                subMenuCloseDelay: menu?.subMenuCloseDelay || 0.1,
                subMenuOpenDelay: menu?.subMenuOpenDelay || 0,
                theme: menu?.theme || "light",
                triggerSubMenuAction: menu?.triggerSubMenuAction || "hover",
                ...menu,
                items: normalizeMenuItems(menu?.items, [...componentPath, "props", "menu", "items"]),
                onClick: onClick,
                onSelect: onSelect,
                onDeselect: onDeselect,
            }}
            arrow={arrow}
            autoAdjustOverflow={autoAdjustOverflow}
            autoFocus={autoFocus}
            destroyOnHidden={destroyOnHidden}
            popupRender={
                popupRender
                    ? (menu) => (
                          <div
                              style={popupRender.styles?.content || {}}
                              className={popupRender.classNames?.content || ""}
                          >
                              {React.cloneElement(menu as React.ReactElement<Record<string, unknown>>, {
                                  style: popupRender.styles?.menu || {},
                                  className: popupRender.classNames?.menu || "",
                              })}
                              {renderDashSlotAtPath(popupRender.children, [
                                  ...componentPath,
                                  "props",
                                  "popupRender",
                                  "children",
                              ])}
                          </div>
                      )
                    : undefined
            }
            getPopupContainer={
                popupContainer ? () => document.querySelector(popupContainer) as HTMLElement : () => document.body
            }
            open={open}
            onOpenChange={onOpenChange}
            placement={placement}
            trigger={trigger}
            mouseEnterDelay={mouseEnterDelay}
            mouseLeaveDelay={mouseLeaveDelay}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {renderRefableChild(children)}
        </AntdDropdown>
    );
};

export default Dropdown;
