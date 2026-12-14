import React, { useCallback, useMemo, useRef } from "react";
import AntdSelect from "antd/es/select";
import { SelectProps } from "props/dataEntry/Select";
import {
    cleanAntdProps,
    normalizeInputSlots,
    normalizeOptions,
    renderDashSlotAtPath,
    sanitizeForDash,
    useAntdDashEventProps,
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
        children,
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
    const resolvedOptions = resolveProp(options, functionContext);
    const Component = AntdSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedOptions = useMemo(
        () => normalizeOptions(resolvedOptions, [...componentPath, "props", "options"]),
        [componentPath, resolvedOptions]
    );
    const dashEventProps = useAntdDashEventProps(
        {
            ...(props as unknown as Record<string, unknown>),
            value: props.value,
        },
        "keyboard"
    );
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const showSearchConfig = useMemo(
        () => (isPlainObject(resolvedShowSearch) ? resolvedShowSearch : {}),
        [resolvedShowSearch]
    );
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const onSearch = useCallback(
        (nextSearchValue: string) => {
            if (typeof showSearchConfig.onSearch === "function") {
                showSearchConfig.onSearch(nextSearchValue);
            }
            setProps?.({ searchValue: nextSearchValue });
        },
        [setProps, showSearchConfig]
    );
    const onChange = useCallback(
        (value: unknown, selectedOption: unknown) => {
            if (typeof dashEventProps.onChange === "function") {
                dashEventProps.onChange(value, selectedOption);
            }
            if (Object.prototype.hasOwnProperty.call(props, "selectedOption")) {
                setProps?.({ selectedOption: sanitizeForDash(selectedOption) });
            }
        },
        [dashEventProps, props, setProps]
    );
    const onSelect = useCallback(
        (selectedValue: unknown, selectedOption: unknown) => {
            if (typeof resolvedAntdProps.onSelect === "function") {
                resolvedAntdProps.onSelect(selectedValue, selectedOption);
            }
            setProps?.({
                ...(Object.prototype.hasOwnProperty.call(props, "selectedValue")
                    ? { selectedValue: sanitizeForDash(selectedValue) }
                    : {}),
                ...(Object.prototype.hasOwnProperty.call(props, "selectedOption")
                    ? { selectedOption: sanitizeForDash(selectedOption) }
                    : {}),
            });
        },
        [props, resolvedAntdProps, setProps]
    );
    const onDeselect = useCallback(
        (selectedValue: unknown, selectedOption: unknown) => {
            if (typeof resolvedAntdProps.onDeselect === "function") {
                resolvedAntdProps.onDeselect(selectedValue, selectedOption);
            }
            setProps?.({
                ...(Object.prototype.hasOwnProperty.call(props, "selectedValue")
                    ? { selectedValue: sanitizeForDash(selectedValue) }
                    : {}),
                ...(Object.prototype.hasOwnProperty.call(props, "selectedOption")
                    ? { selectedOption: sanitizeForDash(selectedOption) }
                    : {}),
            });
        },
        [props, resolvedAntdProps, setProps]
    );
    const onClear = useCallback(() => {
        if (typeof resolvedAntdProps.onClear === "function") {
            resolvedAntdProps.onClear();
        }
    }, [resolvedAntdProps]);
    const onFocus = useCallback(() => {
        if (typeof resolvedAntdProps.onFocus === "function") {
            resolvedAntdProps.onFocus();
        }
    }, [resolvedAntdProps]);
    const onBlur = useCallback(() => {
        if (typeof dashEventProps.onBlur === "function") {
            dashEventProps.onBlur();
        } else if (typeof resolvedAntdProps.onBlur === "function") {
            resolvedAntdProps.onBlur();
        }
    }, [dashEventProps, resolvedAntdProps]);
    const onPopupScroll = useCallback(() => {
        if (typeof resolvedAntdProps.onPopupScroll === "function") {
            resolvedAntdProps.onPopupScroll();
        }
    }, [resolvedAntdProps]);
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
                  renderDashSlotAtPath(resolvedLabelRender(labelProps), ["labelRender", labelProps.value ?? "value"])
            : resolvedLabelRender;
    const resolvedTagRender = resolvedAntdProps.tagRender;
    const tagRenderRef = useRef(resolvedTagRender);
    tagRenderRef.current = resolvedTagRender;
    const tagRenderKeys = useRef(new Map<string, number>());
    const nextTagRenderKey = useRef(0);
    const tagRender = useCallback((...args: unknown[]) => {
        const renderer = tagRenderRef.current;
        if (typeof renderer !== "function") {
            return renderer;
        }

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
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) =>
                  renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues), ["maxTagPlaceholder"])
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, ["maxTagPlaceholder"]);
    const resolvedOptionRender = resolvedAntdProps.optionRender;
    const optionRender =
        typeof resolvedOptionRender === "function"
            ? (option: unknown, info: unknown) => {
                  const data = isPlainObject(option) && isPlainObject(option.data) ? option.data : option;
                  const value = isPlainObject(data) ? data.value : undefined;
                  return renderDashSlotAtPath(resolvedOptionRender(option, info), ["optionRender", value ?? "option"]);
              }
            : resolvedOptionRender;
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactNode) => renderDashSlotAtPath(resolvedPopupRender(menu), ["popupRender"])
            : resolvedPopupRender;

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            {...dashEventProps}
            allowClear={allowClear}
            labelRender={labelRender}
            maxTagPlaceholder={maxTagPlaceholder}
            optionRender={optionRender}
            popupRender={popupRender}
            tagRender={typeof resolvedTagRender === "function" ? tagRender : undefined}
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
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Select;
