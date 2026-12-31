import React, { useCallback, useContext, useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import ConfigProvider from "antd/es/config-provider";
import Empty from "antd/es/empty";
import Input from "antd/es/input";
import type { InputRef } from "antd/es/input";
import Modal from "antd/es/modal";
import Spin from "antd/es/spin";
import antdTheme from "antd/es/theme";
import type { CommandProps } from "props/utilities/Command";
import { renderDashSlotAtPath, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState, stringifyId } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { formatShortcut, useShortcut } from "utils/shortcut";
import { getCodeFontFamily } from "utils/fonts";
import { enabledCommands, filterCommands, matchesCommand, nextCommand, type CommandEntry } from "./commandModel";

const EMPTY_ITEMS: NonNullable<CommandProps["items"]> = [];

const Command = ({
    id,
    className,
    style,
    tabIndex,
    role,
    dir,
    lang,
    hidden,
    loading_state,
    setProps,
    mode = "inline",
    items = EMPTY_ITEMS,
    open,
    searchValue = "",
    placeholder,
    inputLabel,
    title,
    inputClassName,
    inputPrefix,
    inputRender,
    shortcut,
    showShortcut = true,
    shortcutClassName,
    listClassName,
    filterOption = true,
    debounce = 0,
    loading = false,
    disabled = false,
    autoFocus = true,
    closeOnSelect = true,
    clearOnSelect = true,
    emptyText,
    maxHeight = 360,
    activeKey,
    n_selects = 0,
    ...others
}: CommandProps) => {
    const componentPath = [...getContextPath(), "props"];
    const dashLoading = getLoadingState(loading_state);
    const { token } = antdTheme.useToken();
    const { locale, direction } = useContext(ConfigProvider.ConfigContext);
    const chinese = locale?.locale?.startsWith("zh");
    const labels = chinese
        ? { search: "搜索命令", title: "命令面板", results: "搜索结果", busy: "加载中" }
        : { search: "Search commands", title: "Command palette", results: "Search results", busy: "Loading" };

    const uid = useId();
    const listId = `dac-command-list-${uid}`;
    const [localOpen, setLocalOpen] = useState(false);
    const [query, setQuery] = useState(searchValue ?? "");
    const [highlighted, setHighlighted] = useState(activeKey);
    const shortcutLabel = shortcut ? formatShortcut(shortcut) : "";
    const isModal = mode === "modal";
    const isOpen = Boolean((open ?? localOpen) && !disabled && !hidden);
    const rootRef = useRef<HTMLDivElement>(null);
    const inputRef = useRef<InputRef>(null);
    const lastFocus = useRef<HTMLElement | null>(null);
    const panelRef = useRef<HTMLDivElement>(null);
    const activeOption = useRef<HTMLDivElement>(null);
    const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
    const selectCount = useRef(n_selects ?? 0);

    const [source, setSource] = useState({ searchValue, debounce, activeKey });
    if (source.searchValue !== searchValue || !Object.is(source.debounce, debounce) || source.activeKey !== activeKey) {
        setSource({ searchValue, debounce, activeKey });
        if (source.searchValue !== searchValue || !Object.is(source.debounce, debounce)) setQuery(searchValue ?? "");
        if (source.activeKey !== activeKey) setHighlighted(activeKey);
    }
    useLayoutEffect(() => () => clearTimeout(timer.current), [searchValue, debounce]);
    useLayoutEffect(() => {
        selectCount.current = n_selects ?? 0;
    }, [n_selects]);

    const focusInput = useCallback(() => {
        inputRef.current?.focus({ preventScroll: true });
    }, []);
    const restoreFocus = useCallback(() => {
        const previous = lastFocus.current;
        lastFocus.current = null;
        if (previous?.isConnected) previous.focus({ preventScroll: true });
    }, []);
    const changeOpen = useCallback(
        (next: boolean) => {
            if (next === isOpen || (next && (disabled || hidden))) return;
            if (
                next &&
                document.activeElement instanceof HTMLElement &&
                document.activeElement !== inputRef.current?.input
            ) {
                lastFocus.current = document.activeElement;
            }
            setLocalOpen(next);
            setProps?.({ open: next });
        },
        [disabled, hidden, isOpen, setProps]
    );
    useShortcut({ keys: shortcut, disabled: disabled || hidden, allowInInput: true, preventDefault: true }, () => {
        if (isOpen) focusInput();
        else changeOpen(true);
    });

    useEffect(() => {
        if (isOpen && !isModal && autoFocus) {
            const frame = requestAnimationFrame(focusInput);
            return () => cancelAnimationFrame(frame);
        }
    }, [isOpen, isModal, autoFocus, focusInput]);

    useEffect(() => {
        if (!isOpen || isModal) return;
        const dismissOutside = (event: PointerEvent) => {
            if (rootRef.current && !event.composedPath().includes(rootRef.current)) {
                lastFocus.current = null;
                changeOpen(false);
            }
        };
        document.addEventListener("pointerdown", dismissOutside);
        return () => document.removeEventListener("pointerdown", dismissOutside);
    }, [isOpen, isModal, changeOpen]);

    const tree = useMemo(() => {
        const customFilter = typeof filterOption === "object" && filterOption ? resolveProp(filterOption) : null;
        return filterCommands(items, (item) => {
            if (filterOption === false) return true;
            if (typeof customFilter === "function") {
                try {
                    const result: unknown = customFilter(query, item);
                    if (typeof result === "boolean") return result;
                } catch {
                    // A failing app override falls back to the standard filter.
                }
            }
            return matchesCommand(query, item);
        });
    }, [filterOption, items, query]);
    const enabled = useMemo(() => (loading ? [] : enabledCommands(tree)), [loading, tree]);
    const active = enabled.find(({ item }) => item.key === highlighted) ?? enabled[0];
    const effectiveKey = active?.item.key ?? null;
    useEffect(() => {
        // Keyboard navigation publishes directly; filtering can replace or remove its cursor.
        if (isOpen && (highlighted == null || effectiveKey !== highlighted) && effectiveKey !== (activeKey ?? null)) {
            setProps?.({ activeKey: effectiveKey });
        }
    }, [activeKey, effectiveKey, highlighted, isOpen, setProps]);
    const optionId = (path: CommandEntry["path"]) => `${listId}-${path.join("-")}`;
    const activeId = active && optionId(active.path);
    useLayoutEffect(() => {
        const panel = panelRef.current;
        const option = activeOption.current;
        if (!isOpen || !panel || !option) return;
        const bounds = panel.getBoundingClientRect();
        const row = option.getBoundingClientRect();
        if (row.top < bounds.top) panel.scrollTop -= bounds.top - row.top;
        else if (row.bottom > bounds.bottom) panel.scrollTop += row.bottom - bounds.bottom;
    }, [activeId, isOpen, tree]);

    const changeQuery = (next: string) => {
        setQuery(next);
        setHighlighted(null);
        clearTimeout(timer.current);
        if (!isModal && !isOpen) changeOpen(true);
        const publish = () => setProps?.({ searchValue: next });
        if (Number.isFinite(debounce) && debounce > 0) timer.current = setTimeout(publish, debounce);
        else publish();
    };

    const select = (entry: CommandEntry) => {
        if (entry.disabled || disabled || loading || !isOpen) return;
        const updates: Record<string, unknown> = { selectedKey: entry.item.key, n_selects: ++selectCount.current };
        if (clearOnSelect) {
            clearTimeout(timer.current);
            setQuery("");
            setHighlighted(null);
            updates.searchValue = "";
            updates.activeKey = null;
        }
        if (closeOnSelect) {
            setLocalOpen(false);
            updates.open = false;
        }
        setProps?.(updates);
        if (closeOnSelect && !isModal) restoreFocus();
    };

    const onInputKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
        if (event.defaultPrevented || event.nativeEvent.isComposing || event.keyCode === 229) return;
        if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
            event.preventDefault();
            if (!isOpen && !isModal) changeOpen(true);
            const next = nextCommand(enabled, isOpen ? active?.item.key : null, event.key === "ArrowDown" ? 1 : -1);
            if (next && next.item.key !== highlighted) {
                setHighlighted(next.item.key);
                setProps?.({ activeKey: next.item.key });
            }
        } else if (isOpen && event.key === "Enter") {
            event.preventDefault();
            if (active && !event.repeat) select(active);
        } else if (isOpen && event.key === "Escape") {
            event.preventDefault();
            event.stopPropagation();
            changeOpen(false);
            if (!isModal) restoreFocus();
        }
    };

    const renderEntries = (entries: CommandEntry[]): React.ReactNode =>
        entries.map((entry) => {
            const { item, path, children } = entry;
            const entryId = optionId(path);
            const renderSlot = (name: "label" | "icon" | "extra") =>
                renderDashSlotAtPath(item[name], [...componentPath, "items", ...path, name]);
            if (children) {
                return (
                    <div key={entryId} role="group" aria-labelledby={entryId}>
                        <div
                            id={entryId}
                            style={{
                                padding: `${token.paddingXXS}px ${token.paddingXS}px`,
                                color: token.colorTextSecondary,
                            }}
                        >
                            {renderSlot("label")}
                        </div>
                        {renderEntries(children)}
                    </div>
                );
            }
            const isActive = activeId === entryId;
            return (
                <div
                    key={entryId}
                    id={entryId}
                    ref={isActive ? activeOption : undefined}
                    role="option"
                    aria-selected={isActive}
                    aria-disabled={entry.disabled || undefined}
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => select(entry)}
                    style={{
                        display: "flex",
                        alignItems: "center",
                        gap: token.marginXS,
                        padding: `${token.paddingXS}px ${token.paddingSM}px`,
                        borderRadius: token.borderRadiusSM,
                        backgroundColor: isActive ? token.controlItemBgActive : undefined,
                        cursor: entry.disabled ? "not-allowed" : "pointer",
                        color: entry.disabled ? token.colorTextDisabled : token.colorText,
                    }}
                >
                    {item.icon != null && <span aria-hidden="true">{renderSlot("icon")}</span>}
                    <span style={{ flex: 1, minWidth: 0, overflowWrap: "anywhere" }}>{renderSlot("label")}</span>
                    {item.extra != null && (
                        <span style={{ color: token.colorTextDescription }}>{renderSlot("extra")}</span>
                    )}
                </div>
            );
        });

    const input = (
        <Input
            ref={inputRef}
            className={inputClassName}
            role="combobox"
            aria-label={inputLabel ?? placeholder ?? labels.search}
            aria-autocomplete="list"
            aria-controls={isOpen ? listId : undefined}
            aria-expanded={isOpen}
            aria-activedescendant={isOpen ? activeId : undefined}
            autoComplete="off"
            disabled={disabled}
            placeholder={placeholder ?? labels.search}
            value={query}
            prefix={renderDashSlotAtPath(inputPrefix, [...componentPath, "inputPrefix"])}
            suffix={
                shortcutLabel && showShortcut ? (
                    <kbd
                        className={["dac-command-shortcut", shortcutClassName].filter(Boolean).join(" ")}
                        style={{ fontFamily: getCodeFontFamily(token) }}
                        aria-hidden="true"
                    >
                        {shortcutLabel}
                    </kbd>
                ) : undefined
            }
            onFocus={() => {
                if (!isModal) changeOpen(true);
            }}
            onClick={() => {
                if (!isModal) changeOpen(true);
            }}
            onBlur={(event) => {
                if (!isModal && event.relatedTarget && !rootRef.current?.contains(event.relatedTarget)) {
                    lastFocus.current = null;
                    changeOpen(false);
                }
            }}
            onChange={(event) => changeQuery(event.target.value)}
            onKeyDown={onInputKeyDown}
        />
    );
    const wrapInput = inputRender ? resolveProp(inputRender, { component: "Command", id }) : undefined;
    let renderedInput = input;
    if (typeof wrapInput === "function") {
        try {
            const result: unknown = wrapInput(input);
            if (React.isValidElement(result)) renderedInput = result;
        } catch {
            // A missing or failing app renderer must not make the input unusable.
        }
    }

    const results = isOpen && (
        <div
            ref={panelRef}
            className={["dac-command-results", listClassName].filter(Boolean).join(" ")}
            style={{
                position: isModal ? undefined : "absolute",
                zIndex: isModal ? undefined : token.zIndexPopupBase,
                insetInline: 0,
                top: isModal ? undefined : `calc(100% + ${token.marginXXS}px)`,
                marginTop: isModal ? token.marginXS : undefined,
                padding: token.paddingXXS,
                background: token.colorBgElevated,
                border: `1px solid ${token.colorBorderSecondary}`,
                borderRadius: token.borderRadiusLG,
                boxShadow: isModal ? undefined : token.boxShadowSecondary,
                maxHeight: Number.isFinite(maxHeight) && maxHeight > 0 ? maxHeight : 360,
                overflowY: "auto",
                overscrollBehavior: "contain",
            }}
        >
            <div id={listId} role="listbox" aria-label={labels.results} aria-busy={loading}>
                {!loading && renderEntries(tree)}
            </div>
            {loading ? (
                <div role="status" aria-label={labels.busy} style={{ textAlign: "center", padding: token.paddingSM }}>
                    <Spin size="small" />
                </div>
            ) : !tree.length ? (
                <div role="status">
                    {emptyText == null ? (
                        <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} />
                    ) : (
                        renderDashSlotAtPath(emptyText, [...componentPath, "emptyText"])
                    )}
                </div>
            ) : null}
        </div>
    );

    const domAttrs = Object.fromEntries(
        Object.entries(others).filter(([name]) => name.startsWith("data-") || name.startsWith("aria-"))
    );
    return (
        <div
            {...domAttrs}
            ref={rootRef}
            id={id ? stringifyId(id) : undefined}
            className={["dac-command", className].filter(Boolean).join(" ")}
            style={{
                position: "relative",
                minWidth: 0,
                color: token.colorText,
                fontFamily: token.fontFamily,
                fontSize: token.fontSize,
                ...style,
            }}
            dir={dir ?? direction}
            lang={lang}
            role={role}
            tabIndex={tabIndex}
            hidden={hidden}
            data-open={isOpen}
            data-dash-is-loading={dashLoading || undefined}
        >
            {isModal ? (
                <Modal
                    title={title ?? labels.title}
                    open={isOpen}
                    footer={null}
                    onCancel={() => changeOpen(false)}
                    afterOpenChange={(shown) => {
                        if (shown && autoFocus) focusInput();
                        else if (!shown) restoreFocus();
                    }}
                >
                    {renderedInput}
                    {results}
                </Modal>
            ) : (
                <>
                    {renderedInput}
                    {results}
                </>
            )}
        </div>
    );
};

const ThemedCommand = (props: CommandProps) =>
    withDefaultConfigProvider(<Command {...props} />, {
        direction: props.dir === "ltr" || props.dir === "rtl" ? props.dir : undefined,
    });

export default ThemedCommand;
