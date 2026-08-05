import React, { useCallback, useMemo, useRef } from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectProps } from "props/antd";
import {
    cleanAntdProps,
    normalizeItemSlots,
    renderDashSlotAtPath,
    sanitizeForDash,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

type TreeSelectDashProps = TreeSelectProps & {
    changeExtra?: unknown;
    loadedNode?: unknown;
    n_clears?: number;
    n_expands?: number;
    n_focus?: number;
    n_loads?: number;
    n_popup_scrolls?: number;
    n_searches?: number;
    n_selects?: number;
    searchValue?: string;
    selectExtra?: unknown;
    selectedLabels?: unknown;
    selectedNode?: unknown;
    selectedValue?: unknown;
};

/** TreeSelect */
const TreeSelect = (props: TreeSelectProps) => {
    const dashProps = props as TreeSelectDashProps;
    const {
        changeExtra: _changeExtra,
        children,
        loadedNode: _loadedNode,
        loading_state,
        n_clears,
        n_expands,
        n_focus,
        n_loads,
        n_popup_scrolls,
        n_searches,
        n_selects,
        searchValue,
        selectExtra: _selectExtra,
        selectedLabels: _selectedLabels,
        selectedNode: _selectedNode,
        selectedValue: _selectedValue,
        setProps,
        treeData,
        ...antdProps
    } = dashProps;
    void _changeExtra;
    void _loadedNode;
    void _selectExtra;
    void _selectedLabels;
    void _selectedNode;
    void _selectedValue;

    const Component = AntdTreeSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const componentPath = getContextPath();
    const functionContext = { component: "TreeSelect", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedTreeData = resolveProp(treeData, functionContext);
    const normalizedTreeData = useMemo(
        () =>
            normalizeItemSlots(
                resolvedTreeData,
                ["title", "icon", "switcherIcon"],
                [...componentPath, "props", "treeData"]
            ),
        [componentPath, resolvedTreeData]
    );
    const dashEventProps = useAntdDashEventProps(props as unknown as Record<string, unknown>);
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const showSearchConfig = useMemo(
        () => (isPlainObject(resolvedShowSearch) ? resolvedShowSearch : {}),
        [resolvedShowSearch]
    );
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const resolvedLoadData = resolvedAntdProps.loadData;

    const updateCounter = useCallback(
        (name: keyof TreeSelectDashProps, count: number | undefined, state: Record<string, unknown> = {}) => {
            setProps?.({ ...state, [name]: (count || 0) + 1 });
        },
        [setProps]
    );
    const onChange = useCallback(
        (value: unknown, labels: unknown, extra: unknown) => {
            if (typeof dashEventProps.onChange === "function") {
                dashEventProps.onChange(value, labels, extra);
            }
            setProps?.({
                selectedLabels: sanitizeForDash(labels),
                changeExtra: sanitizeForDash(extra),
            });
        },
        [dashEventProps, setProps]
    );
    const onSearch = useCallback(
        (nextSearchValue: string) => {
            if (typeof showSearchConfig.onSearch === "function") {
                showSearchConfig.onSearch(nextSearchValue);
            }
            updateCounter("n_searches", n_searches, { searchValue: nextSearchValue });
        },
        [n_searches, showSearchConfig, updateCounter]
    );
    const onSelect = useCallback(
        (value: unknown, node: unknown, extra: unknown) => {
            if (typeof resolvedAntdProps.onSelect === "function") {
                resolvedAntdProps.onSelect(value, node, extra);
            }
            updateCounter("n_selects", n_selects, {
                selectedValue: sanitizeForDash(value),
                selectedNode: sanitizeForDash(node),
                selectExtra: sanitizeForDash(extra),
            });
        },
        [n_selects, resolvedAntdProps, updateCounter]
    );
    const onClear = useCallback(() => {
        if (typeof resolvedAntdProps.onClear === "function") {
            resolvedAntdProps.onClear();
        }
        updateCounter("n_clears", n_clears, {
            selectedLabels: [],
            changeExtra: null,
        });
    }, [n_clears, resolvedAntdProps, updateCounter]);
    const onFocus = useCallback(() => {
        if (typeof resolvedAntdProps.onFocus === "function") {
            resolvedAntdProps.onFocus();
        }
        updateCounter("n_focus", n_focus);
    }, [n_focus, resolvedAntdProps, updateCounter]);
    const onPopupScroll = useCallback(
        (event: unknown) => {
            if (typeof resolvedAntdProps.onPopupScroll === "function") {
                resolvedAntdProps.onPopupScroll(event);
            }
            updateCounter("n_popup_scrolls", n_popup_scrolls);
        },
        [n_popup_scrolls, resolvedAntdProps, updateCounter]
    );
    const onTreeExpand = useCallback(
        (keys: unknown) => {
            if (typeof resolvedAntdProps.onTreeExpand === "function") {
                resolvedAntdProps.onTreeExpand(keys);
            }
            updateCounter("n_expands", n_expands, {
                treeExpandedKeys: sanitizeForDash(keys),
            });
        },
        [n_expands, resolvedAntdProps, updateCounter]
    );
    const loadData = useCallback(
        async (node: unknown) => {
            if (typeof resolvedLoadData === "function") {
                await resolvedLoadData(node);
            }
            updateCounter("n_loads", n_loads, {
                loadedNode: sanitizeForDash(node),
            });
        },
        [n_loads, resolvedLoadData, updateCounter]
    );
    const onOpenChange = useCallback(
        (open: boolean) => {
            if (typeof resolvedAntdProps.onOpenChange === "function") {
                resolvedAntdProps.onOpenChange(open);
            }
            setProps?.({ open });
        },
        [resolvedAntdProps, setProps]
    );
    const showSearch =
        resolvedShowSearch === true || isPlainObject(resolvedShowSearch)
            ? {
                  ...showSearchConfig,
                  ...(searchValue === undefined ? {} : { searchValue }),
                  onSearch,
              }
            : resolvedShowSearch;
    const allowClear = isPlainObject(resolvedAllowClear)
        ? {
              ...resolvedAllowClear,
              ...(resolvedAllowClear.clearIcon == null
                  ? {}
                  : {
                        clearIcon: renderDashSlotAtPath(resolvedAllowClear.clearIcon as React.ReactNode, [
                            "allowClear",
                            "clearIcon",
                        ]),
                    }),
          }
        : resolvedAllowClear;
    const resolvedTitleRender = resolvedAntdProps.treeTitleRender;
    const treeTitleRender =
        typeof resolvedTitleRender === "function"
            ? (node: unknown) =>
                  renderDashSlotAtPath(resolvedTitleRender(node), [
                      "treeTitleRender",
                      (node as { value?: unknown })?.value ?? "node",
                  ])
            : resolvedTitleRender;
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactElement) => renderDashSlotAtPath(resolvedPopupRender(menu), ["popupRender"])
            : resolvedPopupRender;
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) =>
                  renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues), ["maxTagPlaceholder"])
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, ["maxTagPlaceholder"]);
    const resolvedTagRender = resolvedAntdProps.tagRender;
    const tagRenderRef = useRef(resolvedTagRender);
    tagRenderRef.current = resolvedTagRender;
    const tagRenderKeys = useRef(new Map<string, number>());
    const nextTagRenderKey = useRef(0);
    const tagRender = useCallback((...args: unknown[]) => {
        const renderer = tagRenderRef.current;
        if (typeof renderer !== "function") return renderer;
        const tagProps = args[0];
        const value = isPlainObject(tagProps) ? tagProps.value : undefined;
        const identity = `${typeof value}:${String(value)}`;
        let index = tagRenderKeys.current.get(identity);
        if (index === undefined) {
            index = nextTagRenderKey.current++;
            tagRenderKeys.current.set(identity, index);
        }
        return renderDashSlotAtPath(renderer(...args) as React.ReactNode, ["tagRender", index], index);
    }, []);

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            {...dashEventProps}
            allowClear={allowClear}
            loadData={resolvedLoadData === undefined ? undefined : loadData}
            maxTagPlaceholder={maxTagPlaceholder}
            prefix={renderDashSlotAtPath(resolvedAntdProps.prefix as React.ReactNode, ["prefix"])}
            popupRender={popupRender}
            showSearch={showSearch}
            suffixIcon={renderDashSlotAtPath(resolvedAntdProps.suffixIcon as React.ReactNode, ["suffixIcon"])}
            switcherIcon={renderDashSlotAtPath(resolvedAntdProps.switcherIcon as React.ReactNode, ["switcherIcon"])}
            tagRender={typeof resolvedTagRender === "function" ? tagRender : undefined}
            treeTitleRender={treeTitleRender}
            treeData={normalizedTreeData}
            onChange={onChange}
            onClear={onClear}
            onFocus={onFocus}
            onOpenChange={onOpenChange}
            onPopupScroll={onPopupScroll}
            onSelect={onSelect}
            onTreeExpand={onTreeExpand}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default TreeSelect;
