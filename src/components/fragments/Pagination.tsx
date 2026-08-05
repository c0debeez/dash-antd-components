import React, { useCallback } from "react";
import AntdPagination from "antd/es/pagination";
import { PaginationProps } from "props/navigation";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Pagination */
const Pagination = (props: PaginationProps) => {
    const {
        itemRender,
        showTotal,
        classNames,
        styles,
        loading_state,
        n_changes,
        n_page_size_changes,
        setProps,
        ...antdProps
    } = props;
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
    const onChange = useCallback(
        (current: number, pageSize: number) => setProps?.({ current, pageSize, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );
    const onShowSizeChange = useCallback(
        (current: number, pageSize: number) =>
            setProps?.({
                current,
                pageSize,
                n_changes: (n_changes || 0) + 1,
                n_page_size_changes: (n_page_size_changes || 0) + 1,
            }),
        [n_changes, n_page_size_changes, setProps]
    );

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            itemRender={
                resolvedItemRender
                    ? (page, type, originalElement) =>
                          renderDashSlotAtPath(resolvedItemRender(page, type, originalElement), [
                              "itemRender",
                              type,
                              page,
                          ])
                    : undefined
            }
            showTotal={
                resolvedShowTotal
                    ? (total, range) => renderDashSlotAtPath(resolvedShowTotal(total, range), ["showTotal"])
                    : undefined
            }
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            onChange={onChange}
            onShowSizeChange={onShowSizeChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Pagination;
