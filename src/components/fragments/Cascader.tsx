import { usePickerEvents } from "../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdCascader from "antd/es/cascader";
import { CascaderProps } from "props/dataEntry/Cascader";
import {
    cleanAntdProps,
    normalizeOptions,
    normalizeInputSlots,
    renderDashSlotAtPath,
    renderRefableSlot,
    sanitizeForDash,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

type CascaderDashProps = CascaderProps & {
    autoClearSearchValue?: boolean;
};

/** Cascader */
const Cascader = (props: CascaderProps) => {
    const dashProps = props as CascaderDashProps;
    const {
        children,
        autoClearSearchValue: _autoClearSearchValue,
        loading_state,
        loadedOptions: _loadedOptions,
        options,
        searchValue,
        selectedOptions: _selectedOptions,
        setProps,
        ...antdProps
    } = dashProps;
    void _autoClearSearchValue;
    void _selectedOptions;
    void _loadedOptions;
    const Component = AntdCascader as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const componentPath = getContextPath();
    const functionContext = { component: "Cascader", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const normalizedOptions = useMemo(
        () => normalizeOptions(options, [...componentPath, "props", "options"]),
        [componentPath, options]
    );
    const resolvedOptionRender = resolvedAntdProps.optionRender;
    const resolvedDisplayRender = resolvedAntdProps.displayRender;
    const resolvedTagRender = resolvedAntdProps.tagRender;
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const optionRender =
        typeof resolvedOptionRender === "function"
            ? (option: unknown, info: unknown) => renderDashSlotAtPath(resolvedOptionRender(option, info))
            : resolvedOptionRender;
    const displayRender =
        typeof resolvedDisplayRender === "function"
            ? (labels: unknown[], selectedOptions: unknown[]) =>
                  renderDashSlotAtPath(resolvedDisplayRender(labels, selectedOptions))
            : resolvedDisplayRender;
    const tagRender =
        typeof resolvedTagRender === "function"
            ? (...args: unknown[]) => renderDashSlotAtPath(resolvedTagRender(...args))
            : resolvedTagRender;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) => renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues))
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "maxTagPlaceholder",
              ]);
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactNode) => renderDashSlotAtPath(resolvedPopupRender(menu))
            : resolvedPopupRender;
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const resolvedLoadData = resolvedAntdProps.loadData;

    const { value, change, counters, onOpenChange } = usePickerEvents(props);
    const onChange = useCallback(
        (value: unknown, selectedOptions: unknown) =>
            change(value, {
                selectedOptions: sanitizeForDash(selectedOptions),
            }),
        [change]
    );
    const onSearch = useCallback(
        (searchValue: string) => {
            setProps?.({ searchValue });
        },
        [setProps]
    );
    const loadData = useCallback(
        async (selectedOptions: unknown[]) => {
            if (typeof resolvedLoadData === "function") {
                await resolvedLoadData(selectedOptions);
            }
            setProps?.({
                loadedOptions: sanitizeForDash(selectedOptions),
            });
        },
        [resolvedLoadData, setProps]
    );
    const showSearch = isPlainObject(resolvedShowSearch)
        ? {
              ...resolvedShowSearch,
              ...(resolvedShowSearch.searchIcon == null
                  ? {}
                  : {
                        searchIcon: renderDashSlotAtPath(resolvedShowSearch.searchIcon as React.ReactNode, [
                            ...componentPath,
                            "props",
                            "showSearch",
                            "searchIcon",
                        ]),
                    }),
              ...(searchValue === undefined ? {} : { searchValue }),
              onSearch,
          }
        : resolvedShowSearch === true || searchValue !== undefined
          ? { ...(searchValue === undefined ? {} : { searchValue }), onSearch }
          : resolvedShowSearch;
    const allowClear = isPlainObject(resolvedAllowClear)
        ? {
              ...resolvedAllowClear,
              ...(resolvedAllowClear.clearIcon == null
                  ? {}
                  : {
                        clearIcon: renderDashSlotAtPath(resolvedAllowClear.clearIcon as React.ReactNode, [
                            ...componentPath,
                            "props",
                            "allowClear",
                            "clearIcon",
                        ]),
                    }),
          }
        : resolvedAllowClear;
    const renderedChildren = children == null ? children : renderRefableSlot(children);

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            allowClear={allowClear}
            displayRender={displayRender}
            loadData={resolvedLoadData === undefined ? undefined : loadData}
            maxTagPlaceholder={maxTagPlaceholder}
            options={normalizedOptions}
            optionRender={optionRender}
            popupRender={popupRender}
            showSearch={showSearch}
            tagRender={tagRender}
            {...counters}
            value={value}
            onChange={onChange}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderedChildren}
        </Component>
    );
};

export default Cascader;
