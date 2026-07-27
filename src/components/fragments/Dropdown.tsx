import React, { useCallback } from "react";
import AntdDropdown from "antd/es/dropdown";
import { DropdownProps } from "props/dropdown";
import { normalizeMenuItems, renderDashSlotAtPath, renderRefableChild, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { findNavigationItem, navigateToLink } from "utils/links";

type AntdDropdownMenu = NonNullable<React.ComponentProps<typeof AntdDropdown>["menu"]>;
type MenuClickInfo = Parameters<NonNullable<AntdDropdownMenu["onClick"]>>[0];
type MenuSelectInfo = Parameters<NonNullable<AntdDropdownMenu["onSelect"]>>[0];

/** Dropdown */
const Dropdown = ({
    arrow = false,
    autoAdjustOverflow = true,
    autoFocus = false,
    children,
    destroyOnHidden = false,
    popupRender,
    open,
    onOpenChange: jsOnOpenChange,
    openChangeSource,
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
    void openChangeSource;

    const componentPath = getContextPath();
    const functionContext = {
        component: "Dropdown",
        id: others.id,
        props: {
            ...others,
            arrow,
            autoAdjustOverflow,
            autoFocus,
            destroyOnHidden,
            menu,
            open,
            placement,
            selectedKeys,
            trigger,
        },
    };
    const resolvedClassNames = resolveProp(others.classNames, functionContext) as React.ComponentProps<
        typeof AntdDropdown
    >["classNames"];
    const resolvedStyles = resolveProp(others.styles, functionContext) as React.ComponentProps<
        typeof AntdDropdown
    >["styles"];
    const resolvedOnOpenChange = resolveProp(jsOnOpenChange, functionContext) as
        ((nextOpen: boolean, info: { source: "trigger" | "menu" }) => void) | undefined;
    const resolvedMenu = resolveProp(menu, functionContext) as AntdDropdownMenu | undefined;
    const menuOnClick = resolvedMenu?.onClick;
    const menuOnSelect = resolvedMenu?.onSelect;
    const menuOnDeselect = resolvedMenu?.onDeselect;
    const onOpenChange = useCallback(
        (nextOpen: boolean, info: { source: "trigger" | "menu" }) => {
            resolvedOnOpenChange?.(nextOpen, info);
            if (open === undefined || nextOpen === open) return;
            setProps?.({
                open: nextOpen,
                openChangeSource: info.source,
                n_open_changes: (n_open_changes || 0) + 1,
            });
        },
        [n_open_changes, open, resolvedOnOpenChange, setProps]
    );
    const onClick = useCallback(
        (info: MenuClickInfo) => {
            if (typeof menuOnClick === "function") {
                menuOnClick(info);
            }
            setProps?.({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
            const item = findNavigationItem(resolvedMenu?.items, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [menuOnClick, n_clicks, resolvedMenu?.items, setProps]
    );
    const onSelect = useCallback(
        (info: MenuSelectInfo) => {
            if (typeof menuOnSelect === "function") {
                menuOnSelect(info);
            }
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [menuOnSelect, n_selects, setProps]
    );
    const onDeselect = useCallback(
        (info: MenuSelectInfo) => {
            if (typeof menuOnDeselect === "function") {
                menuOnDeselect(info);
            }
            setProps?.({ selectedKeys: info.selectedKeys, n_selects: (n_selects || 0) + 1 });
        },
        [menuOnDeselect, n_selects, setProps]
    );
    const { classNames: _classNames, styles: _styles, ...antdProps } = others;
    void _classNames;
    void _styles;

    return withDefaultConfigProvider(
        <AntdDropdown
            menu={{
                forceSubMenuRender: resolvedMenu?.forceSubMenuRender || false,
                multiple: resolvedMenu?.multiple || false,
                selectable: resolvedMenu?.selectable ?? false,
                selectedKeys,
                subMenuCloseDelay: resolvedMenu?.subMenuCloseDelay || 0.1,
                subMenuOpenDelay: resolvedMenu?.subMenuOpenDelay || 0,
                theme: resolvedMenu?.theme || "light",
                triggerSubMenuAction: resolvedMenu?.triggerSubMenuAction || "hover",
                ...resolvedMenu,
                items: normalizeMenuItems(resolvedMenu?.items, [...componentPath, "props", "menu", "items"]),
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
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            trigger={trigger}
            mouseEnterDelay={mouseEnterDelay}
            mouseLeaveDelay={mouseLeaveDelay}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...antdProps}
        >
            {renderRefableChild(children)}
        </AntdDropdown>
    );
};

export default Dropdown;
