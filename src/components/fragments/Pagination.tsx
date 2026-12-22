import React, { useCallback } from "react";
import AntdPagination from "antd/es/pagination";
import { PaginationProps } from "props/navigation";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Pagination */
const Pagination = (props: PaginationProps) => {
    const { itemRender, showTotal, components, classNames, styles, loading_state, setProps, ...antdProps } = props;
    const Component = AntdPagination as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = {
        component: "Pagination",
        id: antdProps.id,
        props: antdProps,
    };
    const resolvedItemRender = resolveProp(itemRender, functionContext) as React.ComponentProps<
        typeof AntdPagination
    >["itemRender"];
    const resolvedShowTotal = resolveProp(showTotal, functionContext) as React.ComponentProps<
        typeof AntdPagination
    >["showTotal"];
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdPagination
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdPagination
    >["styles"];
    const resolvedComponents = resolveProp(components, functionContext) as React.ComponentProps<
        typeof AntdPagination
    >["components"];
    const onChange = useCallback(
        (current: number, pageSize: number, info?: { recommendPage?: number }) =>
            setProps?.({
                current,
                pageSize,
                ...(info?.recommendPage === undefined ? {} : { recommendPage: info.recommendPage }),
            }),
        [setProps]
    );
    const onShowSizeChange = useCallback(
        (current: number, pageSize: number) =>
            setProps?.({
                current,
                pageSize,
            }),
        [setProps]
    );

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            itemRender={
                resolvedItemRender
                    ? (
                          page: number,
                          type: "page" | "prev" | "next" | "jump-prev" | "jump-next",
                          originalElement: React.ReactNode
                      ) => renderDashSlotAtPath(resolvedItemRender(page, type, originalElement))
                    : undefined
            }
            showTotal={
                resolvedShowTotal
                    ? (total: number, range: [number, number]) => renderDashSlotAtPath(resolvedShowTotal(total, range))
                    : undefined
            }
            components={resolvedComponents}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            onChange={onChange}
            onShowSizeChange={onShowSizeChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Pagination;
