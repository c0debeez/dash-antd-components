import React, { useCallback } from "react";
import AntdPagination from "antd/es/pagination";
import { PaginationProps } from "props/navigation";
import { cleanAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Pagination */
const Pagination = (props: PaginationProps) => {
    const { loading_state, n_changes, n_page_size_changes, setProps } = props;
    const Component = AntdPagination as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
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
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            onChange={onChange}
            onShowSizeChange={onShowSizeChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Pagination;
