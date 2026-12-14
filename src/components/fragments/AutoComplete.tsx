import React, { useCallback, useEffect, useMemo, useRef } from "react";
import AntdAutoComplete from "antd/es/auto-complete";
import { AutoCompleteProps } from "props/dataEntry/AutoComplete";
import {
    cleanAntdProps,
    normalizeAutoCompleteOptions,
    normalizeInputSlots,
    renderRefableSlot,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

/** AutoComplete */
const AutoComplete = (props: AutoCompleteProps) => {
    const {
        children,
        loading_state,
        options,
        searchValue: _searchValue,
        selectedValue: _selectedValue,
        setProps,
        ...antdProps
    } = props;
    void _selectedValue;

    const componentPath = getContextPath();
    const functionContext = { component: "AutoComplete", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedOptions = resolveProp(options, functionContext);
    const Component = AntdAutoComplete as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedOptions = useMemo(
        () => normalizeAutoCompleteOptions(resolvedOptions, [...componentPath, "props", "options"]),
        [componentPath, resolvedOptions]
    );
    const renderedChildren =
        children == null
            ? children
            : React.cloneElement<{ style?: React.CSSProperties }>(renderRefableSlot(children), {
                  style: { display: "block", width: "100%" },
              });
    const resolvedStyle = resolvedAntdProps.style;
    const componentStyle =
        children == null
            ? resolvedStyle
            : {
                  ...(isPlainObject(resolvedStyle) ? resolvedStyle : {}),
                  boxShadow:
                      isPlainObject(resolvedStyle) && resolvedStyle.boxShadow != null
                          ? resolvedStyle.boxShadow
                          : "none",
              };
    const lastSearchValue = useRef(_searchValue);
    useEffect(() => {
        lastSearchValue.current = _searchValue;
    }, [_searchValue]);
    const onSearch = useCallback(
        (searchValue: string) => {
            if (searchValue !== lastSearchValue.current) {
                lastSearchValue.current = searchValue;
                setProps?.({ searchValue });
            }
        },
        [setProps]
    );
    const onSelect = useCallback((value: unknown) => setProps?.({ value, selectedValue: value }), [setProps]);
    const showSearch = isPlainObject(resolvedAntdProps.showSearch)
        ? { ...resolvedAntdProps.showSearch, onSearch }
        : resolvedAntdProps.showSearch === false
          ? false
          : { onSearch };

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            style={componentStyle}
            options={normalizedOptions}
            showSearch={showSearch}
            onSelect={onSelect}
            {...useAntdDashEventProps(
                { ...(props as unknown as Record<string, unknown>), value: props.value },
                "keyboard"
            )}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderedChildren}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default AutoComplete;
