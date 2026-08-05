import React, { useCallback, useMemo } from "react";
import AntdTransfer from "antd/es/transfer";
import { TransferProps } from "props/antd";
import {
    getOptionLabel,
    normalizeRenderProp,
    normalizeTransferDataSource,
    renderDashSlotAtPath,
    resolveAntdProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type TransferDashProps = TransferProps & {
    n_scrolls?: number;
    n_searches?: number;
    n_selection_changes?: number;
    scrollDirection?: "left" | "right";
    scrollPosition?: { scrollLeft: number; scrollTop: number };
    searchDirection?: "left" | "right";
    searchValue?: string;
    sourceSelectedKeys?: React.Key[];
    targetSelectedKeys?: React.Key[];
};

/** Transfer */
const Transfer = (props: TransferDashProps) => {
    const {
        children,
        dataSource,
        loading_state,
        n_changes,
        n_scrolls,
        n_searches,
        n_selection_changes,
        render,
        setProps,
        ...antdProps
    } = props;
    const Component = AntdTransfer as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedDataSource = useMemo(() => normalizeTransferDataSource(dataSource), [dataSource]);
    const resolvedProps = useMemo(() => {
        const resolved = resolveAntdProps(antdProps as Record<string, unknown>);
        const context = { props };
        const resolvedRender = resolveProp(render, context);

        [
            "direction",
            "moveKeys",
            "scrollDirection",
            "scrollPosition",
            "searchDirection",
            "searchValue",
            "sourceSelectedKeys",
            "targetSelectedKeys",
        ].forEach((prop) => delete resolved[prop]);
        if (Array.isArray(resolved.actions)) {
            resolved.actions = renderDashSlotAtPath(resolved.actions as React.ReactNode, ["actions"]);
        }
        if (Array.isArray(resolved.titles)) {
            resolved.titles = renderDashSlotAtPath(resolved.titles as React.ReactNode, ["titles"]);
        }
        if (Array.isArray(resolved.selectAllLabels)) {
            resolved.selectAllLabels = renderDashSlotAtPath(resolved.selectAllLabels as React.ReactNode, [
                "selectAllLabels",
            ]);
        }
        if (resolved.selectionsIcon) {
            resolved.selectionsIcon = renderDashSlotAtPath(resolved.selectionsIcon as React.ReactNode, [
                "selectionsIcon",
            ]);
        }
        if (resolved.locale && typeof resolved.locale === "object") {
            const locale = { ...(resolved.locale as Record<string, unknown>) };
            locale.notFoundContent = renderDashSlotAtPath(locale.notFoundContent as React.ReactNode, [
                "locale",
                "notFoundContent",
            ]);
            resolved.locale = locale;
        }

        return {
            ...resolved,
            footer: normalizeRenderProp(resolved.footer, ["footer"], true),
            render:
                typeof resolvedRender === "function"
                    ? (item: Record<string, unknown>) =>
                          renderDashSlotAtPath(resolvedRender(item) as React.ReactNode, [
                              "render",
                              item.key ?? item.value ?? "item",
                          ])
                    : undefined,
        };
    }, [antdProps, props, render]);
    const onChange = useCallback(
        (targetKeys: unknown, direction: "left" | "right", moveKeys: unknown[]) =>
            setProps?.({ targetKeys, direction, moveKeys, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );
    const onSelectChange = useCallback(
        (nextSourceSelectedKeys: React.Key[], nextTargetSelectedKeys: React.Key[]) =>
            setProps?.({
                selectedKeys: [...nextSourceSelectedKeys, ...nextTargetSelectedKeys],
                sourceSelectedKeys: nextSourceSelectedKeys,
                targetSelectedKeys: nextTargetSelectedKeys,
                n_selection_changes: (n_selection_changes || 0) + 1,
            }),
        [n_selection_changes, setProps]
    );
    const onSearch = useCallback(
        (direction: "left" | "right", value: string) =>
            setProps?.({
                searchDirection: direction,
                searchValue: value,
                n_searches: (n_searches || 0) + 1,
            }),
        [n_searches, setProps]
    );
    const onScroll = useCallback(
        (direction: "left" | "right", event: React.UIEvent<HTMLElement>) =>
            setProps?.({
                scrollDirection: direction,
                scrollPosition: {
                    scrollLeft: event.currentTarget.scrollLeft,
                    scrollTop: event.currentTarget.scrollTop,
                },
                n_scrolls: (n_scrolls || 0) + 1,
            }),
        [n_scrolls, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...resolvedProps}
            dataSource={normalizedDataSource}
            render={resolvedProps.render || ((item: Record<string, unknown>) => getOptionLabel(item))}
            onChange={onChange}
            onScroll={onScroll}
            onSearch={onSearch}
            onSelectChange={onSelectChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Transfer;
