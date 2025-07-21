import React, { useCallback } from "react";
import { Dropdown as AntdDropdown } from "antd";
import { DropdownProps } from "props/dropdown";

/**
 * Dropdown
 */
const Dropdown = (props: DropdownProps) => {
    const {
        activeKey,
        arrow,
        autoAdjustOverflow,
        autoFocus,
        children,
        destroyPopupOnHide,
        dropdownRender,
        open,
        placement,
        popupContainer,
        selectedKeys,
        menu,
        trigger,
        n_clicks,
        loading_state,
        setProps,
        ...others
    } = props;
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
            destroyPopupOnHide={destroyPopupOnHide}
            dropdownRender={
                dropdownRender
                    ? (menu) => (
                          <div
                              style={dropdownRender.styles?.content || {}}
                              className={dropdownRender.classNames?.content || ""}
                          >
                              {React.cloneElement(menu as React.ReactElement, {
                                  style: dropdownRender.styles?.menu || {},
                                  className: dropdownRender.classNames?.menu || "",
                              })}
                              {dropdownRender.children}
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
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdDropdown>
    );
};

Dropdown.defaultProps = {
    arrow: false,
    autoAdjustOverflow: true,
    autoFocus: false,
    destroyPopupOnHide: false,
    placement: "bottomLeft",
    trigger: ["hover"],
    mouseEnterDelay: 0.15,
    mouseLeaveDelay: 0.1,
};

export default Dropdown;
