import { SearchOutlined } from "@ant-design/icons";
import React, { useCallback, useEffect, useMemo, useState } from "react";
import AntdButton from "antd/es/button";
import AntdInput from "antd/es/input";
import AntdSpace from "antd/es/space";
import AntdTable from "antd/es/table";
import { TableProps } from "props/dataDisplay";
import {
    normalizeItemSlots,
    normalizeRenderProp,
    renderDashSlot,
    renderDashSlotAtPath,
    resolveAntdProps,
    sanitizeForDash,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

const renderTableDashSlot = (slot: React.ReactNode): React.ReactNode => {
    if (
        slot &&
        typeof slot === "object" &&
        (slot as { namespace?: unknown }).namespace === "dash_antd_components" &&
        (slot as { type?: unknown }).type === "Sortable"
    ) {
        const descriptor = slot as unknown as {
            namespace: string;
            type: string;
            props?: Record<string, unknown>;
        };
        return renderDashSlot({
            ...descriptor,
            props: {
                ...descriptor.props,
                handle: renderDashSlot(descriptor.props?.handle as React.ReactNode),
            },
        } as unknown as React.ReactNode);
    }
    return renderDashSlot(slot);
};

const normalizeColumns = (
    columns: unknown,
    componentPath: unknown[],
    onEdit?: (record: Record<string, unknown>, dataIndex: string, value: string) => void,
    activeFilters?: Record<string, unknown>
): unknown => {
    const normalized = normalizeItemSlots(columns, ["filterDropdown", "filterIcon", "sortIcon"], componentPath);
    if (!Array.isArray(normalized)) return normalized;

    return normalized.map((column, index) => {
        if (!column || typeof column !== "object") return column;
        const next = { ...(column as Record<string, unknown>) };
        const columnPath = [...componentPath, index];
        if (Object.prototype.hasOwnProperty.call(next, "title")) {
            const title = next.title as React.ReactNode;
            const isSortableTitle =
                !!title &&
                typeof title === "object" &&
                (title as { namespace?: unknown }).namespace === "dash_antd_components" &&
                (title as { type?: unknown }).type === "Sortable";
            next.title = isSortableTitle
                ? renderTableDashSlot(title)
                : renderDashSlotAtPath(title, [...columnPath, "title"]);
        }
        if (next.searchable === true && typeof next.dataIndex === "string") {
            const dataIndex = next.dataIndex;
            next.filterDropdown = ({
                clearFilters,
                close,
                confirm,
                selectedKeys,
                setSelectedKeys,
            }: {
                clearFilters?: () => void;
                close: () => void;
                confirm: () => void;
                selectedKeys: React.Key[];
                setSelectedKeys: (keys: React.Key[]) => void;
            }) => (
                <div style={{ padding: 8 }} onKeyDown={(event) => event.stopPropagation()}>
                    <AntdInput
                        autoFocus
                        placeholder={`搜索 ${String(next.title || dataIndex)}`}
                        value={selectedKeys[0] == null ? "" : String(selectedKeys[0])}
                        onChange={(event) => setSelectedKeys(event.target.value ? [event.target.value] : [])}
                        onPressEnter={() => confirm()}
                        style={{ display: "block", marginBottom: 8 }}
                    />
                    <AntdSpace>
                        <AntdButton type="primary" size="small" icon={<SearchOutlined />} onClick={() => confirm()}>
                            搜索
                        </AntdButton>
                        <AntdButton size="small" onClick={() => clearFilters?.()}>
                            重置
                        </AntdButton>
                        <AntdButton type="link" size="small" onClick={() => close()}>
                            关闭
                        </AntdButton>
                    </AntdSpace>
                </div>
            );
            next.filterIcon = (filtered: boolean) => (
                <SearchOutlined style={{ color: filtered ? "var(--ant-color-primary)" : undefined }} />
            );
            next.onFilter = (value: unknown, record: Record<string, unknown>) =>
                String(record[dataIndex] ?? "")
                    .toLowerCase()
                    .includes(String(value).toLowerCase());
            const searchText = Array.isArray(activeFilters?.[dataIndex])
                ? String((activeFilters?.[dataIndex] as unknown[])[0] ?? "")
                : "";
            if (searchText) {
                next.render = (value: unknown) => {
                    const text = String(value ?? "");
                    const start = text.toLowerCase().indexOf(searchText.toLowerCase());
                    if (start < 0) return text;
                    return (
                        <span>
                            {text.slice(0, start)}
                            <mark>{text.slice(start, start + searchText.length)}</mark>
                            {text.slice(start + searchText.length)}
                        </span>
                    );
                };
            }
            delete next.searchable;
        }
        if (next.editable === true && typeof next.dataIndex === "string") {
            const dataIndex = next.dataIndex;
            next.render = (value: unknown, record: Record<string, unknown>) => (
                <AntdInput
                    size="small"
                    value={value == null ? "" : String(value)}
                    onChange={(event) => onEdit?.(record, dataIndex, event.target.value)}
                />
            );
            delete next.editable;
        } else if (typeof next.render === "function") {
            const renderer = next.render as (...args: unknown[]) => React.ReactNode;
            next.render = (...args: unknown[]) => renderDashSlotAtPath(renderer(...args), [...columnPath, "render"]);
        } else if (typeof next.dataIndex === "string" || Array.isArray(next.dataIndex)) {
            next.render = (value: React.ReactNode) => renderTableDashSlot(value);
        }
        if (Array.isArray(next.children)) {
            next.children = normalizeColumns(next.children, [...columnPath, "children"], onEdit, activeFilters);
        }
        return next;
    });
};

/** Table with JSON-safe sorting, filtering, selection and expansion state. */
const Table = (props: TableProps) => {
    const {
        columns,
        children,
        dataSource,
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
    const {
        columns: _resolvedColumns,
        expandable: _resolvedExpandable,
        rowSelection: _resolvedRowSelection,
        ...resolvedTableProps
    } = resolved;
    resolvedTableProps.title = normalizeRenderProp(resolvedTableProps.title, ["props", "title"], true);
    resolvedTableProps.footer = normalizeRenderProp(resolvedTableProps.footer, ["props", "footer"], true);
    void _resolvedColumns;
    void _resolvedExpandable;
    void _resolvedRowSelection;
    const [localDataSource, setLocalDataSource] = useState(dataSource);
    useEffect(() => setLocalDataSource(dataSource), [dataSource]);
    const editCell = useCallback(
        (record: Record<string, unknown>, dataIndex: string, value: string) => {
            if (!Array.isArray(localDataSource)) return;
            const next = (localDataSource as Array<Record<string, unknown>>).map((item) =>
                item.key === record.key ? { ...item, [dataIndex]: value } : item
            );
            setLocalDataSource(next);
            setProps?.({ dataSource: next });
        },
        [localDataSource, setProps]
    );
    const normalizedColumns = useMemo(() => {
        const functionColumns = resolveProp(columns, { props });
        const activeFilters = props.filters && typeof props.filters === "object" ? props.filters : undefined;
        return normalizeColumns(functionColumns, [...componentPath, "props", "columns"], editCell, activeFilters);
    }, [columns, componentPath, editCell, props]);
    const normalizedRowSelection = rowSelection
        ? (() => {
              const selection = resolveProp(rowSelection, { props }) as Record<string, unknown>;
              const renderCell = selection.renderCell;
              const selections = Array.isArray(selection.selections)
                  ? selection.selections.map((item) => {
                        if (!item || typeof item !== "object") return item;
                        const config = item as Record<string, unknown>;
                        const preset = config.preset;
                        if (!["all", "odd", "even"].includes(String(preset))) return item;
                        return {
                            ...config,
                            onSelect: (changeableRowKeys: React.Key[]) => {
                                const next = changeableRowKeys.filter((_, index) =>
                                    preset === "all" ? true : preset === "odd" ? index % 2 === 0 : index % 2 === 1
                                );
                                setProps?.({ selectedRowKeys: next });
                            },
                        };
                    })
                  : selection.selections;
              return {
                  ...selection,
                  selections,
                  selectedRowKeys,
                  ...(typeof renderCell === "function"
                      ? {
                            renderCell: (...args: unknown[]) =>
                                renderDashSlotAtPath(renderCell(...args), [
                                    ...componentPath,
                                    "props",
                                    "rowSelection",
                                    "renderCell",
                                ]),
                        }
                      : {}),
                  onChange: (keys: React.Key[], rows: unknown[]) =>
                      setProps?.({
                          selectedRowKeys: keys,
                          selectedRows: sanitizeForDash(rows),
                          n_selection_changes: (n_selection_changes || 0) + 1,
                      }),
              };
          })()
        : undefined;
    const normalizedExpandable = expandable
        ? (() => {
              const expansion = {
                  ...(resolveProp(expandable, { props }) as Record<string, unknown>),
              };
              const expandedRowRender = expansion.expandedRowRender;
              const expandIcon = expansion.expandIcon;
              const rowExpandable = expansion.rowExpandable;

              // Never pass unresolved JSON function references to rc-table.
              // It invokes these values directly when a row is expanded.
              delete expansion.expandedRowRender;
              delete expansion.expandIcon;
              delete expansion.rowExpandable;

              return {
                  ...expansion,
                  expandedRowKeys,
                  ...(typeof expandedRowRender === "function"
                      ? {
                            expandedRowRender: (...args: unknown[]) =>
                                renderDashSlotAtPath(expandedRowRender(...args), [
                                    ...componentPath,
                                    "props",
                                    "expandable",
                                    "expandedRowRender",
                                ]),
                        }
                      : {}),
                  ...(typeof expandIcon === "function"
                      ? {
                            expandIcon: (...args: unknown[]) =>
                                renderDashSlotAtPath(expandIcon(...args), [
                                    ...componentPath,
                                    "props",
                                    "expandable",
                                    "expandIcon",
                                ]),
                        }
                      : {}),
                  ...(typeof rowExpandable === "function" ? { rowExpandable } : {}),
                  onExpandedRowsChange: (keys: readonly React.Key[]) =>
                      setProps?.({
                          expandedRowKeys: [...keys],
                          n_expand_changes: (n_expand_changes || 0) + 1,
                      }),
              };
          })()
        : undefined;

    return (
        <AntdTable
            {...(resolvedTableProps as React.ComponentProps<typeof AntdTable>)}
            dataSource={localDataSource as React.ComponentProps<typeof AntdTable>["dataSource"]}
            columns={
                columns === undefined
                    ? undefined
                    : (normalizedColumns as React.ComponentProps<typeof AntdTable>["columns"])
            }
            rowSelection={normalizedRowSelection as React.ComponentProps<typeof AntdTable>["rowSelection"]}
            expandable={normalizedExpandable as unknown as React.ComponentProps<typeof AntdTable>["expandable"]}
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
