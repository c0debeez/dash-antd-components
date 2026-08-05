import React, { useCallback, useMemo } from "react";
import AntdMentions from "antd/es/mentions";
import { MentionsProps } from "props/antd";
import {
    cleanAntdProps,
    normalizeOptions,
    renderDashSlotAtPath,
    sanitizeForDash,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

type MentionsDashProps = MentionsProps & {
    n_clears?: number;
    n_focus?: number;
    n_popup_scrolls?: number;
    n_resizes?: number;
    n_searches?: number;
    n_selects?: number;
    resizeInfo?: {
        height?: number;
        width?: number;
    };
    searchPrefix?: string;
    searchValue?: string;
    selectedOption?: Record<string, unknown>;
    selectedPrefix?: string;
};

const serializeMentionOption = (option: unknown): unknown => {
    if (!option || typeof option !== "object") {
        return sanitizeForDash(option);
    }
    const source = option as Record<string, unknown>;
    return sanitizeForDash({
        ...source,
        label: React.isValidElement(source.label) ? source.value : source.label,
    });
};

/** Mentions */
const Mentions = (props: MentionsProps) => {
    const dashProps = props as MentionsDashProps;
    const {
        children: _children,
        loading_state,
        n_clears,
        n_focus,
        n_popup_scrolls,
        n_resizes,
        n_searches,
        n_selects,
        options,
        resizeInfo: _resizeInfo,
        searchPrefix: _searchPrefix,
        searchValue: _searchValue,
        selectedOption: _selectedOption,
        selectedPrefix: _selectedPrefix,
        setProps,
        ...antdProps
    } = dashProps;
    void _resizeInfo;
    void _children;
    void _searchPrefix;
    void _searchValue;
    void _selectedOption;
    void _selectedPrefix;
    const Component = AntdMentions as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = { component: "Mentions", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedOptions = resolveProp(options, functionContext);
    const normalizedOptions = useMemo(() => normalizeOptions(resolvedOptions), [resolvedOptions]);
    const dashEventProps = useAntdDashEventProps(props as unknown as Record<string, unknown>);
    const commonOnBlur = dashEventProps.onBlur as (() => void) | undefined;
    const resolvedAllowClear = resolvedAntdProps.allowClear;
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

    const onSearch = useCallback(
        (searchValue: string, searchPrefix: string) =>
            setProps?.({
                searchValue,
                searchPrefix,
                n_searches: (n_searches || 0) + 1,
            }),
        [n_searches, setProps]
    );
    const onSelect = useCallback(
        (selectedOption: unknown, selectedPrefix: string) =>
            setProps?.({
                selectedOption: serializeMentionOption(selectedOption),
                selectedPrefix,
                n_selects: (n_selects || 0) + 1,
            }),
        [n_selects, setProps]
    );
    const onClear = useCallback(() => setProps?.({ n_clears: (n_clears || 0) + 1 }), [n_clears, setProps]);
    const onFocus = useCallback(() => setProps?.({ n_focus: (n_focus || 0) + 1 }), [n_focus, setProps]);
    const onBlur = useCallback(() => commonOnBlur?.(), [commonOnBlur]);
    const onPopupScroll = useCallback(
        () => setProps?.({ n_popup_scrolls: (n_popup_scrolls || 0) + 1 }),
        [n_popup_scrolls, setProps]
    );
    const onResize = useCallback(
        (resizeInfo: { height?: number; width?: number }) =>
            setProps?.({
                resizeInfo,
                n_resizes: (n_resizes || 0) + 1,
            }),
        [n_resizes, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            {...dashEventProps}
            allowClear={allowClear}
            options={normalizedOptions}
            onSearch={onSearch}
            onSelect={onSelect}
            onClear={onClear}
            onFocus={onFocus}
            onBlur={onBlur}
            onPopupScroll={onPopupScroll}
            onResize={onResize}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Mentions;
