import { useTagRenderer } from "hooks/useTagRenderer";
import { inputCounters, useDashValue } from "../../hooks/useDashInputEvents";
import React, { useMemo } from "react";
import AntdSelect from "antd/es/select";
import { SelectProps } from "props/dataEntry/Select";
import {
    cleanAntdProps,
    normalizeInputSlots,
    normalizeOptions,
    renderDashSlotAtPath,
    sanitizeForDash,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

type SelectDashProps = SelectProps & {
    labelRender?: unknown;
    loadingIcon?: React.ReactNode;
    removeIcon?: React.ReactNode;
    selectedOption?: unknown;
    selectedValue?: unknown;
    autoClearSearchValue?: boolean;
    filterOption?: boolean | unknown;
    filterSort?: unknown;
    optionFilterProp?: string | string[];
};

/** Select */
const Select = (props: SelectProps) => {
    const dashProps = props as SelectDashProps;
    const {
        autoClearSearchValue: _autoClearSearchValue,
        filterOption: _filterOption,
        filterSort: _filterSort,
        loading_state,
        optionFilterProp: _optionFilterProp,
        options,
        searchValue,
        selectedOption: _selectedOption,
        selectedValue: _selectedValue,
        setProps,
        ...antdProps
    } = dashProps;
    void _selectedOption;
    void _selectedValue;
    void _autoClearSearchValue;
    void _filterOption;
    void _filterSort;
    void _optionFilterProp;

    const componentPath = getContextPath();
    const functionContext = { component: "Select", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const Component = AntdSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedOptions = useMemo(
        () => normalizeOptions(options, [...componentPath, "props", "options"]),
        [componentPath, options]
    );
    const { local, change, flush } = useDashValue(props.value, props.debounce, setProps);
    const counters = inputCounters(props as unknown as Record<string, unknown>, "keyboard", flush);
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const showSearchConfig = isPlainObject(resolvedShowSearch) ? resolvedShowSearch : {};
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const onSearch = (nextSearchValue: string) => {
        if (typeof showSearchConfig.onSearch === "function") {
            showSearchConfig.onSearch(nextSearchValue);
        }
        setProps?.({ searchValue: nextSearchValue });
    };
    const onChange = (value: unknown, selectedOption: unknown) => {
        if (typeof resolvedAntdProps.onChange === "function") {
            resolvedAntdProps.onChange(value, selectedOption);
        }
        change(value, { selectedOption: sanitizeForDash(selectedOption) });
    };
    const onSelect = (selectedValue: unknown, selectedOption: unknown) => {
        if (typeof resolvedAntdProps.onSelect === "function") {
            resolvedAntdProps.onSelect(selectedValue, selectedOption);
        }
        setProps?.({
            selectedValue: sanitizeForDash(selectedValue),
            selectedOption: sanitizeForDash(selectedOption),
        });
    };
    const onDeselect = (selectedValue: unknown, selectedOption: unknown) => {
        if (typeof resolvedAntdProps.onDeselect === "function") {
            resolvedAntdProps.onDeselect(selectedValue, selectedOption);
        }
        setProps?.({
            selectedValue: sanitizeForDash(selectedValue),
            selectedOption: sanitizeForDash(selectedOption),
        });
    };
    const onClear = () => {
        if (typeof resolvedAntdProps.onClear === "function") {
            resolvedAntdProps.onClear();
        }
    };
    const onFocus = () => {
        if (typeof resolvedAntdProps.onFocus === "function") {
            resolvedAntdProps.onFocus();
        }
    };
    const rawOnBlur = (props as unknown as Record<string, unknown>).onBlur;
    const onBlur = (...args: unknown[]) => {
        if (typeof resolvedAntdProps.onBlur === "function" && typeof rawOnBlur !== "function") {
            resolvedAntdProps.onBlur(...args);
        }
        if (typeof counters.onBlur === "function") {
            counters.onBlur(...args);
        }
    };
    const onPopupScroll = () => {
        if (typeof resolvedAntdProps.onPopupScroll === "function") {
            resolvedAntdProps.onPopupScroll();
        }
    };
    const onOpenChange = (open: boolean) => {
        if (typeof resolvedAntdProps.onOpenChange === "function") {
            resolvedAntdProps.onOpenChange(open);
        }
        setProps?.({ open });
    };

    const showSearch =
        resolvedShowSearch === false
            ? false
            : resolvedShowSearch === true || isPlainObject(resolvedShowSearch) || searchValue !== undefined
              ? {
                    ...showSearchConfig,
                    ...(searchValue === undefined ? {} : { searchValue }),
                    ...(showSearchConfig.searchIcon == null
                        ? {}
                        : {
                              searchIcon: renderDashSlotAtPath(showSearchConfig.searchIcon as React.ReactNode, [
                                  ...componentPath,
                                  "props",
                                  "showSearch",
                                  "searchIcon",
                              ]),
                          }),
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
                            ...componentPath,
                            "props",
                            "allowClear",
                            "clearIcon",
                        ]),
                    }),
          }
        : resolvedAllowClear;
    const resolvedLabelRender = resolvedAntdProps.labelRender;
    const labelRender =
        typeof resolvedLabelRender === "function"
            ? (labelProps: { value?: unknown; label?: unknown }) =>
                  renderDashSlotAtPath(resolvedLabelRender(labelProps))
            : resolvedLabelRender;
    const tagRender = useTagRenderer(resolvedAntdProps.tagRender);
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) => renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues))
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "maxTagPlaceholder",
              ]);
    const resolvedOptionRender = resolvedAntdProps.optionRender;
    const optionRender =
        typeof resolvedOptionRender === "function"
            ? (option: unknown, info: unknown) => renderDashSlotAtPath(resolvedOptionRender(option, info))
            : resolvedOptionRender;
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactNode) => renderDashSlotAtPath(resolvedPopupRender(menu))
            : resolvedPopupRender;

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            {...counters}
            value={setProps ? local : resolvedAntdProps.value}
            allowClear={allowClear}
            labelRender={labelRender}
            maxTagPlaceholder={maxTagPlaceholder}
            optionRender={optionRender}
            popupRender={popupRender}
            tagRender={tagRender}
            options={normalizedOptions}
            showSearch={showSearch}
            onBlur={onBlur}
            onChange={onChange}
            onClear={onClear}
            onDeselect={onDeselect}
            onFocus={onFocus}
            onOpenChange={onOpenChange}
            onPopupScroll={onPopupScroll}
            onSelect={onSelect}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Select;
