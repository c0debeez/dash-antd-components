import React, { useCallback, useMemo } from "react";
import AntdAutoComplete from "antd/es/auto-complete";
import { AutoCompleteProps } from "props/antd";
import { cleanAntdProps, normalizeAutoCompleteOptions, renderRefableSlot, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { isPlainObject } from "utils/funcs";

/** AutoComplete */
const AutoComplete = (props: AutoCompleteProps) => {
    const {
        children,
        loading_state,
        n_searches,
        n_selects,
        options,
        searchValue: _searchValue,
        selectedValue: _selectedValue,
        setProps,
        ...antdProps
    } = props;
    void _searchValue;
    void _selectedValue;

    const Component = AntdAutoComplete as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedOptions = useMemo(() => normalizeAutoCompleteOptions(options), [options]);
    const renderedChildren = children == null ? children : renderRefableSlot(children);
    const onSearch = useCallback(
        (searchValue: string) => setProps?.({ searchValue, n_searches: (n_searches || 0) + 1 }),
        [n_searches, setProps]
    );
    const onSelect = useCallback(
        (value: unknown) => setProps?.({ value, selectedValue: value, n_selects: (n_selects || 0) + 1 }),
        [n_selects, setProps]
    );
    const showSearch = isPlainObject(antdProps.showSearch)
        ? { ...antdProps.showSearch, onSearch }
        : antdProps.showSearch === false
          ? false
          : { onSearch };

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            options={normalizedOptions}
            showSearch={showSearch}
            onSelect={onSelect}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderedChildren}
        </Component>
    );
};

export default AutoComplete;
