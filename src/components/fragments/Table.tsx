import React, { useMemo } from "react";
import AntdTable from "antd/es/table";
import { TableProps } from "props/dataDisplay";
import {
    normalizeItemSlots,
    renderDashSlot,
    renderDashSlotAtPath,
    resolveAntdProps,
    sanitizeForDash,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Table with JSON-safe sorting, filtering, selection and expansion state. */
const Table = (props: TableProps) => {
    const {
        columns,
        children,
        expandable,
        expandedRowKeys,
        loading_state,
        n_changes,
        n_expand_changes,
        n_selection_changes,
        rowSelection,
        selectedRowKeys,
        setProps,
        summary,
    } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const normalizedColumns = useMemo(() => {
        const functionColumns = resolveProp(columns, { props });
        return normalizeItemSlots(functionColumns, ["title"], [...componentPath, "props", "columns"]);
    }, [columns, componentPath, props]);
    const normalizedRowSelection = rowSelection
        ? {
              ...(resolveProp(rowSelection, { props }) as Record<string, unknown>),
              selectedRowKeys,
              onChange: (keys: React.Key[], rows: unknown[]) =>
                  setProps?.({
                      selectedRowKeys: keys,
                      selectedRows: sanitizeForDash(rows),
                      n_selection_changes: (n_selection_changes || 0) + 1,
                  }),
          }
        : undefined;
    const normalizedExpandable = expandable
        ? {
              ...(resolveProp(expandable, { props }) as Record<string, unknown>),
              expandedRowKeys,
              onExpandedRowsChange: (keys: readonly React.Key[]) =>
                  setProps?.({
                      expandedRowKeys: [...keys],
                      n_expand_changes: (n_expand_changes || 0) + 1,
                  }),
          }
        : undefined;

    return (
        <AntdTable
            {...(resolved as React.ComponentProps<typeof AntdTable>)}
            columns={
                columns === undefined
                    ? undefined
                    : (normalizedColumns as React.ComponentProps<typeof AntdTable>["columns"])
            }
            rowSelection={normalizedRowSelection as React.ComponentProps<typeof AntdTable>["rowSelection"]}
            expandable={normalizedExpandable as React.ComponentProps<typeof AntdTable>["expandable"]}
            summary={
                summary === undefined
                    ? undefined
                    : () => renderDashSlotAtPath(summary, [...componentPath, "props", "summary"])
            }
            onChange={(paginationInfo, filters, sorter, extra) =>
                setProps?.({
                    paginationInfo: sanitizeForDash(paginationInfo),
                    filters: sanitizeForDash(filters),
                    sorter: sanitizeForDash(sorter),
                    currentDataSource: sanitizeForDash(extra.currentDataSource),
                    n_changes: (n_changes || 0) + 1,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdTable>
    );
};

export default Table;
