import React, { useCallback } from "react";
import { Dropdown as AntdDropdown } from "antd";
import { DropdownProps } from "../../props/dropdown";
import { getLoadingState } from "../../utils/dash3";

/** Dropdown */
const Dropdown = ({
    activeKey,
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
    menu,
    trigger = ["hover"],
    mouseEnterDelay = 0.15,
    mouseLeaveDelay = 0.1,
    n_clicks,
    loading_state,
    setProps,
    ...others
}: DropdownProps) => {
    const onOpenChange = useCallback((e) => setProps({ open: e }), [open]); // eslint-disable-line react-hooks/exhaustive-deps
    const onClick = useCallback(
        (info) => {
            setProps({ activeKey: info.key, n_clicks: (n_clicks || 0) + 1 });
        },
        [activeKey, n_clicks] // eslint-disable-line react-hooks/exhaustive-deps
    );
    const onSelect = useCallback(
        (info) => {
            setProps({ selectedKeys: info.selectedKeys });
        },
        [selectedKeys] // eslint-disable-line react-hooks/exhaustive-deps
    );
    const onDeselect = useCallback(
        (info) => {
            setProps({ selectedKeys: info.selectedKeys });
        },
        [selectedKeys] // eslint-disable-line react-hooks/exhaustive-deps
    );
    return (
        <AntdDropdown
            menu={{
                onClick: onClick,
                onSelect: onSelect,
                onDeselect: onDeselect,
                forceSubMenuRender: menu?.forceSubMenuRender || false,
                inlineIndent: menu?.inlineIndent || 24,
                multiple: menu?.multiple || false,
                selectable: menu?.selectable || true,
                subMenuCloseDelay: menu?.subMenuCloseDelay || 0.1,
                subMenuOpenDelay: menu?.subMenuOpenDelay || 0,
                theme: menu?.theme || "light",
                triggerSubMenuAction: menu?.triggerSubMenuAction || "hover",
                ...menu,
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
                              {React.cloneElement(menu as React.ReactElement, {
                                  style: popupRender.styles?.menu || {},
                                  className: popupRender.classNames?.menu || "",
                              })}
                              {popupRender.children}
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
            {children}
        </AntdDropdown>
    );
};

export default Dropdown;
