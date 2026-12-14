import React, { useCallback, useMemo } from "react";
import AntdMentions from "antd/es/mentions";
import { MentionsProps } from "props/dataEntry/Mentions";
import {
    cleanAntdProps,
    normalizeOptions,
    renderDashSlotAtPath,
    sanitizeForDash,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

type MentionsDashProps = MentionsProps & {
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
    const componentPath = getContextPath();
    const functionContext = { component: "Mentions", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedOptions = resolveProp(options, functionContext);
    const normalizedOptions = useMemo(
        () => normalizeOptions(resolvedOptions, [...componentPath, "props", "options"]),
        [componentPath, resolvedOptions]
    );
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactElement) => renderDashSlotAtPath(resolvedPopupRender(menu), ["popupRender"])
            : resolvedPopupRender;
    const dashEventProps = useAntdDashEventProps(
        {
            ...(props as unknown as Record<string, unknown>),
            value: props.value,
        },
        "keyboard"
    );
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
            }),
        [setProps]
    );
    const onSelect = useCallback(
        (selectedOption: unknown, selectedPrefix: string) =>
            setProps?.({
                selectedOption: serializeMentionOption(selectedOption),
                selectedPrefix,
            }),
        [setProps]
    );
    const onBlur = useCallback(() => commonOnBlur?.(), [commonOnBlur]);
    const onResize = useCallback(
        (resizeInfo: { height?: number; width?: number }) =>
            setProps?.({
                resizeInfo,
            }),
        [setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            {...dashEventProps}
            allowClear={allowClear}
            options={normalizedOptions}
            popupRender={popupRender}
            onSearch={onSearch}
            onSelect={onSelect}
            onBlur={onBlur}
            onResize={onResize}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Mentions;
