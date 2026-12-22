import React, { useCallback, useMemo } from "react";
import AntdTransfer from "antd/es/transfer";
import { TransferProps } from "props/dataEntry/Transfer";
import {
    getOptionLabel,
    normalizeRenderProp,
    normalizeTransferDataSource,
    renderDashSlotAtPath,
    resolveAntdProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type TransferDashProps = TransferProps & {
    scrollDirection?: "left" | "right";
    scrollPosition?: { scrollLeft: number; scrollTop: number };
    searchDirection?: "left" | "right";
    searchValue?: string;
    sourceSelectedKeys?: React.Key[];
    targetSelectedKeys?: React.Key[];
};

/** Transfer */
const Transfer = (props: TransferDashProps) => {
    const { dataSource, listRender, loading_state, render, setProps, ...antdProps } = props;
    const Component = AntdTransfer as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const componentPath = getContextPath();
    const normalizedDataSource = useMemo(
        () => normalizeTransferDataSource(dataSource, [...componentPath, "props", "dataSource"]),
        [componentPath, dataSource]
    );
    const resolvedListRender = resolveProp(listRender, { component: "Transfer", id: props.id, props });
    const resolvedProps = useMemo(() => {
        const resolved = resolveAntdProps(antdProps as Record<string, unknown>, componentPath);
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
            resolved.actions = renderDashSlotAtPath(resolved.actions as React.ReactNode, [
                ...componentPath,
                "props",
                "actions",
            ]);
        }
        if (Array.isArray(resolved.titles)) {
            resolved.titles = renderDashSlotAtPath(resolved.titles as React.ReactNode, [
                ...componentPath,
                "props",
                "titles",
            ]);
        }
        if (Array.isArray(resolved.selectAllLabels)) {
            resolved.selectAllLabels = renderDashSlotAtPath(resolved.selectAllLabels as React.ReactNode, [
                ...componentPath,
                "props",
                "selectAllLabels",
            ]);
        }
        if (resolved.selectionsIcon) {
            resolved.selectionsIcon = renderDashSlotAtPath(resolved.selectionsIcon as React.ReactNode, [
                ...componentPath,
                "props",
                "selectionsIcon",
            ]);
        }
        if (resolved.locale && typeof resolved.locale === "object") {
            const locale = { ...(resolved.locale as Record<string, unknown>) };
            locale.notFoundContent = renderDashSlotAtPath(locale.notFoundContent as React.ReactNode, [
                ...componentPath,
                "props",
                "locale",
                "notFoundContent",
            ]);
            resolved.locale = locale;
        }

        return {
            ...resolved,
            footer:
                typeof resolved.footer === "function"
                    ? normalizeRenderProp(resolved.footer, undefined)
                    : normalizeRenderProp(resolved.footer, [...componentPath, "props", "footer"], true),
            render:
                typeof resolvedRender === "function"
                    ? (item: Record<string, unknown>) => renderDashSlotAtPath(resolvedRender(item) as React.ReactNode)
                    : undefined,
        };
    }, [antdProps, componentPath, props, render]);
    const onChange = useCallback(
        (targetKeys: unknown, direction: "left" | "right", moveKeys: unknown[]) =>
            setProps?.({ targetKeys, direction, moveKeys }),
        [setProps]
    );
    const onSelectChange = useCallback(
        (nextSourceSelectedKeys: React.Key[], nextTargetSelectedKeys: React.Key[]) =>
            setProps?.({
                selectedKeys: [...nextSourceSelectedKeys, ...nextTargetSelectedKeys],
                sourceSelectedKeys: nextSourceSelectedKeys,
                targetSelectedKeys: nextTargetSelectedKeys,
            }),
        [setProps]
    );
    const onSearch = useCallback(
        (direction: "left" | "right", value: string) =>
            setProps?.({
                searchDirection: direction,
                searchValue: value,
            }),
        [setProps]
    );
    const onScroll = useCallback(
        (direction: "left" | "right", event: React.UIEvent<HTMLElement>) =>
            setProps?.({
                scrollDirection: direction,
                scrollPosition: {
                    scrollLeft: event.currentTarget.scrollLeft,
                    scrollTop: event.currentTarget.scrollTop,
                },
            }),
        [setProps]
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
            {typeof resolvedListRender === "function"
                ? (list: { direction: "left" | "right" }) => renderDashSlotAtPath(resolvedListRender(list))
                : undefined}
        </Component>
    );
};

export default Transfer;
