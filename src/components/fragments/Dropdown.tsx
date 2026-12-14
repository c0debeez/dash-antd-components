import React, { useCallback } from "react";
import { createPortal } from "react-dom";
import AntdDropdown from "antd/es/dropdown";
import { DropdownProps } from "props/navigation/Dropdown";
import { normalizeMenuItems, renderDashSlotAtPath, renderRefableChild, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState, stringifyId } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { findNavigationItem, navigateToLink } from "utils/links";
import { useDropdownTextSelection } from "./dropdownTextSelection";

type AntdDropdownMenu = NonNullable<React.ComponentProps<typeof AntdDropdown>["menu"]>;
type MenuClickInfo = Parameters<NonNullable<AntdDropdownMenu["onClick"]>>[0];
type MenuSelectInfo = Parameters<NonNullable<AntdDropdownMenu["onSelect"]>>[0];

function selectionAnchorStyle(
    rect: DropdownProps["selectionRect"],
    placement: NonNullable<DropdownProps["placement"]>,
    offset: number
): React.CSSProperties {
    let left = -9999;
    let top = -9999;
    if (rect) {
        const { width, height } = rect;
        left = rect.left + width / 2;
        top = rect.top + height / 2;
        if (placement.startsWith("top")) top = rect.top - offset;
        if (placement.startsWith("bottom")) top = rect.top + height + offset;
        if (placement.startsWith("left")) left = rect.left - offset;
        if (placement.startsWith("right")) left = rect.left + width + offset;
        if (placement.endsWith("Left")) left = rect.left;
        if (placement.endsWith("Right")) left = rect.left + width;
        if (placement.endsWith("Top")) top = rect.top;
        if (placement.endsWith("Bottom")) top = rect.top + height;
    }
    return { position: "fixed", display: "block", pointerEvents: "none", width: 1, height: 1, left, top };
}

/** Dropdown */
const Dropdown = ({
    arrow = false,
    autoAdjustOverflow = true,
    autoFocus = false,
    children,
    destroyOnHidden = false,
    popupRender,
    open,
    openChangeSource,
    placement = "bottomLeft",
    popupContainer,
    selectedKeys,
    activeKey,
    menu,
    trigger = ["hover"],
    selectionMinLength = 1,
    selectionOffset = 4,
    clearSelectionOnClick = true,
    selectedText: _selectedText,
    selectionRect: _selectionRect,
    n_selections = 0,
    mouseEnterDelay = 0.15,
    mouseLeaveDelay = 0.1,
    n_clicks,
    loading_state,
    setProps,
    ...others
}: DropdownProps) => {
    void activeKey;
    void openChangeSource;
    void _selectedText;
    void _selectionRect;

    const componentPath = getContextPath();
    const selectionMode = trigger.includes("selection");
    const { regionRef, popupPointer, snapshot, snapshotRef, dismiss } = useDropdownTextSelection(
        selectionMode && !others.disabled && !others.hidden,
        Number.isFinite(selectionMinLength) ? Math.max(1, Math.ceil(selectionMinLength)) : 1,
        n_selections,
        setProps
    );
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
    const resolvedMenu = resolveProp(menu, functionContext) as AntdDropdownMenu | undefined;
    const onOpenChange = useCallback(
        (nextOpen: boolean, info: { source: "trigger" | "menu" }) => {
            if (selectionMode) {
                if (nextOpen || !snapshotRef.current) return;
                dismiss(false);
            }
            setProps?.({
                open: nextOpen,
                openChangeSource: info.source,
            });
        },
        [dismiss, selectionMode, setProps, snapshotRef]
    );
    const onClick = useCallback(
        (info: MenuClickInfo) => {
            const selection = selectionMode ? snapshotRef.current : null;
            if (selection) {
                dismiss(false);
                const nativeSelection = window.getSelection();
                if (
                    clearSelectionOnClick &&
                    nativeSelection?.rangeCount &&
                    (nativeSelection.isCollapsed ||
                        regionRef.current?.contains(nativeSelection.getRangeAt(0).commonAncestorContainer))
                ) {
                    nativeSelection.removeAllRanges();
                }
            }
            setProps?.({
                activeKey: info.key,
                n_clicks: (n_clicks || 0) + 1,
                ...(selection
                    ? {
                          selectedText: selection.text,
                          selectionRect: selection.rect,
                          open: false,
                          openChangeSource: "menu",
                      }
                    : {}),
            });
            const item = findNavigationItem(resolvedMenu?.items, info.key);
            if (item && !info.domEvent.defaultPrevented) navigateToLink(item, info.domEvent, false);
        },
        [clearSelectionOnClick, dismiss, n_clicks, regionRef, resolvedMenu?.items, selectionMode, setProps, snapshotRef]
    );
    const onSelect = useCallback(
        (info: MenuSelectInfo) => {
            setProps?.({ selectedKeys: info.selectedKeys });
        },
        [setProps]
    );
    const onDeselect = useCallback(
        (info: MenuSelectInfo) => {
            setProps?.({ selectedKeys: info.selectedKeys });
        },
        [setProps]
    );
    const { classNames: _classNames, styles: _styles, ...antdProps } = others;
    void _classNames;
    void _styles;

    const { id, style, className, role, dir, lang, tabIndex, hidden, ...popupProps } = antdProps;
    const isDashAttribute = (name: string) => name.startsWith("data-") || name.startsWith("aria-");
    const loading = getLoadingState(loading_state) || undefined;
    const dropdown = (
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
            open={selectionMode ? !!snapshot && open !== false && !others.disabled && !hidden : open}
            onOpenChange={onOpenChange}
            placement={placement}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            trigger={selectionMode ? [] : trigger.filter((mode) => mode !== "selection")}
            mouseEnterDelay={mouseEnterDelay}
            mouseLeaveDelay={mouseLeaveDelay}
            data-dash-is-loading={selectionMode ? undefined : loading}
            {...(selectionMode
                ? Object.fromEntries(Object.entries(popupProps).filter(([key]) => !isDashAttribute(key)))
                : antdProps)}
        >
            {selectionMode ? (
                <span
                    aria-hidden
                    style={selectionAnchorStyle(
                        snapshot?.rect,
                        placement,
                        Number.isFinite(selectionOffset) ? Math.max(0, selectionOffset) : 4
                    )}
                />
            ) : (
                renderRefableChild(children)
            )}
        </AntdDropdown>
    );
    if (!selectionMode) return withDefaultConfigProvider(dropdown);

    const attributes = Object.fromEntries(Object.entries(popupProps).filter(([key]) => isDashAttribute(key)));
    return withDefaultConfigProvider(
        <div
            {...attributes}
            id={id == null ? undefined : stringifyId(id)}
            ref={regionRef}
            style={{ userSelect: "text", ...style }}
            className={className}
            role={role}
            dir={dir}
            lang={lang}
            tabIndex={tabIndex}
            hidden={hidden}
            data-dash-is-loading={loading}
            onPointerDownCapture={(event) => {
                if (!(event.target instanceof Node && event.currentTarget.contains(event.target))) {
                    popupPointer.current = event.nativeEvent;
                }
            }}
        >
            {children}
            {typeof document !== "undefined" && createPortal(dropdown, document.body)}
        </div>
    );
};

export default Dropdown;
