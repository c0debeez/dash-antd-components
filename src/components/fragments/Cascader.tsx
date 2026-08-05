import React, { useCallback, useMemo } from "react";
import AntdCascader from "antd/es/cascader";
import { CascaderProps } from "props/antd";
import {
    cleanAntdProps,
    normalizeOptions,
    renderDashSlotAtPath,
    renderRefableSlot,
    sanitizeForDash,
    withDefaultConfigProvider,
} from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

/** Cascader */
const Cascader = (props: CascaderProps) => {
    const {
        children,
        loading_state,
        loadedOptions: _loadedOptions,
        n_changes,
        n_clears,
        n_loads,
        n_searches,
        options,
        searchValue: _searchValue,
        selectedOptions: _selectedOptions,
        setProps,
        ...antdProps
    } = props;
    void _searchValue;
    void _selectedOptions;
    void _loadedOptions;
    const Component = AntdCascader as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = { component: "Cascader", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedOptions = resolveProp(options, functionContext);
    const normalizedOptions = useMemo(() => normalizeOptions(resolvedOptions), [resolvedOptions]);
    const resolvedOptionRender = resolvedAntdProps.optionRender;
    const resolvedDisplayRender = resolvedAntdProps.displayRender;
    const resolvedTagRender = resolvedAntdProps.tagRender;
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const optionRender =
        typeof resolvedOptionRender === "function"
            ? (option: unknown, info: unknown) =>
                  renderDashSlotAtPath(resolvedOptionRender(option, info), [
                      "optionRender",
                      (option as { value?: unknown })?.value ?? "option",
                  ])
            : resolvedOptionRender;
    const displayRender =
        typeof resolvedDisplayRender === "function"
            ? (labels: unknown[], selectedOptions: unknown[]) =>
                  renderDashSlotAtPath(resolvedDisplayRender(labels, selectedOptions), ["displayRender"])
            : resolvedDisplayRender;
    const tagRender =
        typeof resolvedTagRender === "function"
            ? (...args: unknown[]) => renderDashSlotAtPath(resolvedTagRender(...args), ["tagRender"])
            : resolvedTagRender;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) =>
                  renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues), ["maxTagPlaceholder"])
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, ["maxTagPlaceholder"]);
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactNode) => renderDashSlotAtPath(resolvedPopupRender(menu), ["popupRender"])
            : resolvedPopupRender;
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const resolvedLoadData = resolvedAntdProps.loadData;

    const onChange = useCallback(
        (value: unknown, selectedOptions: unknown) =>
            setProps?.({
                value,
                selectedOptions: sanitizeForDash(selectedOptions),
                n_changes: (n_changes || 0) + 1,
            }),
        [n_changes, setProps]
    );
    const onClear = useCallback(
        () =>
            setProps?.({
                selectedOptions: [],
                n_clears: (n_clears || 0) + 1,
            }),
        [n_clears, setProps]
    );
    const onOpenChange = useCallback((open: boolean) => setProps?.({ open }), [setProps]);
    const onSearch = useCallback(
        (searchValue: string) => {
            setProps?.({ searchValue, n_searches: (n_searches || 0) + 1 });
        },
        [n_searches, setProps]
    );
    const loadData = useCallback(
        async (selectedOptions: unknown[]) => {
            if (typeof resolvedLoadData === "function") {
                await resolvedLoadData(selectedOptions);
            }
            setProps?.({
                loadedOptions: sanitizeForDash(selectedOptions),
                n_loads: (n_loads || 0) + 1,
            });
        },
        [n_loads, resolvedLoadData, setProps]
    );
    const showSearch = isPlainObject(resolvedShowSearch)
        ? {
              ...resolvedShowSearch,
              ...(resolvedShowSearch.searchIcon == null
                  ? {}
                  : {
                        searchIcon: renderDashSlotAtPath(resolvedShowSearch.searchIcon as React.ReactNode, [
                            "showSearch",
                            "searchIcon",
                        ]),
                    }),
              onSearch,
          }
        : resolvedShowSearch === true
          ? { onSearch }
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
    const renderedChildren = children == null ? children : renderRefableSlot(children);

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            allowClear={allowClear}
            displayRender={displayRender}
            loadData={resolvedLoadData === undefined ? undefined : loadData}
            maxTagPlaceholder={maxTagPlaceholder}
            options={normalizedOptions}
            optionRender={optionRender}
            popupRender={popupRender}
            showSearch={showSearch}
            tagRender={tagRender}
            onChange={onChange}
            onClear={onClear}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderedChildren}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Cascader;
