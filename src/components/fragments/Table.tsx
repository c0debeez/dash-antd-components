import { SearchOutlined } from "@ant-design/icons";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import AntdButton from "antd/es/button";
import AntdInput from "antd/es/input";
import AntdSpace from "antd/es/space";
import AntdTable from "antd/es/table";
import type { TooltipProps } from "antd/es/tooltip";
import { TableProps } from "props/dataDisplay/Table";
import {
    normalizeItemSlots,
    normalizeRenderProp,
    renderDashSlot,
    renderDashSlotAtPath,
    resolveAntdProps,
    sanitizeForDash,
} from "utils/antd";
import { getContextPath, getLayoutProps, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import type { TableColumnDragConfig } from "./TableSortableColumns";
import { AsyncBoundary } from "./AsyncBoundary";
import { cellRenderer, type RowActions } from "./tableCellRenderers";
import TableOverflowText from "./TableOverflowText";
import { isTableColumnHidden, resolveLocalSorter } from "./tableColumnOptions";

const LazyTableSortableColumns = React.lazy(() => import(/* webpackChunkName: "async-dnd" */ "./TableSortableColumns"));

const renderTableDashSlot = (slot: React.ReactNode, path?: unknown[]): React.ReactNode => {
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
    return renderDashSlotAtPath(slot, path);
};

const EditableCell = ({
    value,
    onSave,
    requiredMessage,
}: {
    value: unknown;
    onSave: (value: string) => void;
    requiredMessage?: string;
}) => {
    const text = value == null ? "" : String(value);
    const [editing, setEditing] = useState(false);
    const [draft, setDraft] = useState(text);
    const [error, setError] = useState(false);
    const inputRef = useRef<React.ElementRef<typeof AntdInput>>(null);
    const committing = useRef(false);
    const [sourceText, setSourceText] = useState(text);
    if (text !== sourceText) {
        setSourceText(text);
        setDraft(text);
        setEditing(false);
        setError(false);
    }
    useEffect(() => {
        if (editing) inputRef.current?.focus();
    }, [editing]);
    const save = () => {
        if (committing.current) return;
        if (requiredMessage && !draft.trim()) {
            setError(true);
            return;
        }
        committing.current = true;
        setEditing(false);
        onSave(draft);
    };
    return editing ? (
        <>
            <AntdInput
                ref={inputRef}
                value={draft}
                variant="filled"
                status={error ? "error" : undefined}
                aria-invalid={error}
                onChange={(event) => {
                    setDraft(event.target.value);
                    setError(false);
                }}
                onPressEnter={save}
                onBlur={save}
            />
            {error && (
                <div role="alert" style={{ color: "var(--ant-color-error)" }}>
                    {requiredMessage}
                </div>
            )}
        </>
    ) : (
        <button
            type="button"
            onClick={() => {
                committing.current = false;
                setDraft(text);
                setEditing(true);
            }}
            style={{
                padding: "4px 12px",
                width: "100%",
                textAlign: "start",
                cursor: "pointer",
                background: "transparent",
                border: "1px solid var(--ant-color-border)",
                borderRadius: "var(--ant-border-radius-sm)",
            }}
        >
            {text}
        </button>
    );
};

const normalizeColumns = (
    columns: unknown,
    componentPath: unknown[],
    rowActions: RowActions,
    onEdit?: (record: Record<string, unknown>, index: number, dataIndex: string, value: string) => void,
    activeFilters?: Record<string, unknown>,
    recordPath?: (record: Record<string, unknown>) => unknown[] | undefined,
    visible?: ReadonlySet<unknown>
): unknown => {
    const normalized = normalizeItemSlots(columns, ["filterDropdown", "filterIcon", "sortIcon"], componentPath);
    if (!Array.isArray(normalized)) return normalized;

    return normalized.map((column, index) => {
        if (!column || typeof column !== "object") return column;
        const next = { ...(column as Record<string, unknown>) };
        const builtin = !next.editable && !next.render && next.renderType ? cellRenderer(next, rowActions) : undefined;
        if (next.type === "expand") return AntdTable.EXPAND_COLUMN;
        if (next.type === "selection") return AntdTable.SELECTION_COLUMN;
        if (visible && isTableColumnHidden(next, visible)) next.hidden = true;
        if (next.sorter !== undefined) next.sorter = resolveLocalSorter(next.sorter, next.dataIndex);
        const ellipsis = next.ellipsis as { showTitle?: boolean; tooltip?: true | TooltipProps } | undefined;
        const tooltip = next.editable ? undefined : ellipsis?.tooltip;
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
                confirm: (options?: { closeDropdown: boolean }) => void;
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
                        <AntdButton type="link" size="small" onClick={() => confirm({ closeDropdown: false })}>
                            筛选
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
        if (next.editable && typeof next.dataIndex === "string") {
            const dataIndex = next.dataIndex;
            const editable = next.editable;
            const saveOnBlur = typeof editable === "object" && "saveOnBlur" in editable && editable.saveOnBlur === true;
            const requiredMessage =
                typeof editable === "object" &&
                "requiredMessage" in editable &&
                typeof editable.requiredMessage === "string"
                    ? editable.requiredMessage
                    : undefined;
            next.render = (value: unknown, record: Record<string, unknown>, index: number) =>
                saveOnBlur ? (
                    <EditableCell
                        value={value}
                        requiredMessage={requiredMessage}
                        onSave={(text) => onEdit?.(record, index, dataIndex, text)}
                    />
                ) : (
                    <AntdInput
                        size="small"
                        value={value == null ? "" : String(value)}
                        onChange={(event) => onEdit?.(record, index, dataIndex, event.target.value)}
                    />
                );
            delete next.editable;
        } else if (typeof next.render === "function") {
            const renderer = next.render as (...args: unknown[]) => React.ReactNode;
            next.render = (...args: unknown[]) => renderDashSlotAtPath(renderer(...args));
        } else if (builtin) {
            next.render = builtin;
        } else if (typeof next.dataIndex === "string" || Array.isArray(next.dataIndex)) {
            const dataIndex = Array.isArray(next.dataIndex) ? next.dataIndex : [next.dataIndex];
            next.render = (value: React.ReactNode, record: Record<string, unknown>) => {
                if (value == null || typeof value !== "object") return value;
                const path = recordPath?.(record);
                return renderTableDashSlot(value, path ? [...path, ...dataIndex] : undefined);
            };
        }
        if (Array.isArray(next.children)) {
            next.children = normalizeColumns(
                next.children,
                [...columnPath, "children"],
                rowActions,
                onEdit,
                activeFilters,
                recordPath,
                visible
            );
        } else if (tooltip) {
            next.ellipsis = { showTitle: false };
            const render = next.render as ((...args: unknown[]) => React.ReactNode) | undefined;
            next.render = (...args: unknown[]) => (
                <TableOverflowText tooltip={tooltip === true ? {} : tooltip}>
                    {render ? render(...args) : (args[0] as React.ReactNode)}
                </TableOverflowText>
            );
        }
        return next;
    });
};

/** Table with JSON-safe sorting, filtering, selection and expansion state. */
const Table = (props: TableProps) => {
    const {
        columns,
        dataSource,
        expandable,
        expandedRowKeys,
        loading_state,
        rowSelection,
        selectedRowKeys,
        scrollTo,
        visibleColumns,
        setProps,
        summary,
    } = props;
    const tableRef = useRef<React.ElementRef<typeof AntdTable>>(null);
    useEffect(() => {
        if (scrollTo !== undefined) {
            tableRef.current?.scrollTo(scrollTo);
        }
    }, [scrollTo]);
    const componentPath = getContextPath();
    const latestProps = useRef(props);
    latestProps.current = props;
    const functionContext = useMemo(
        () => ({
            get props() {
                return latestProps.current;
            },
        }),
        []
    );
    const resolvedTableProps = resolveAntdProps(
        {
            ...props,
            columns: undefined,
            dataSource: undefined,
            expandable: undefined,
            rowSelection: undefined,
        } as unknown as Record<string, unknown>,
        componentPath
    );
    delete resolvedTableProps.eventData;
    delete resolvedTableProps.rowAction;
    resolvedTableProps.title =
        typeof resolvedTableProps.title === "function"
            ? normalizeRenderProp(resolvedTableProps.title, undefined)
            : normalizeRenderProp(resolvedTableProps.title, [...componentPath, "props", "title"], true);
    resolvedTableProps.footer =
        typeof resolvedTableProps.footer === "function"
            ? normalizeRenderProp(resolvedTableProps.footer, undefined)
            : normalizeRenderProp(resolvedTableProps.footer, [...componentPath, "props", "footer"], true);
    if (resolvedTableProps.locale && typeof resolvedTableProps.locale === "object") {
        const locale = resolvedTableProps.locale as Record<string, unknown>;
        resolvedTableProps.locale = {
            ...locale,
            emptyText: renderDashSlotAtPath(locale.emptyText as React.ReactNode, [
                ...componentPath,
                "props",
                "locale",
                "emptyText",
            ]),
        };
    }
    delete resolvedTableProps.scrollTo;
    delete resolvedTableProps.visibleColumns;
    const components = resolvedTableProps.components as Record<string, unknown> | undefined;
    if (components && typeof components.ExpandIcon === "function") {
        resolvedTableProps.components = {
            ...components,
            ExpandIcon: normalizeRenderProp(components.ExpandIcon, undefined),
        };
    }
    const localDataSource = dataSource;
    const resolvedRowKey = useMemo(() => resolveProp(props.rowKey, functionContext), [props.rowKey, functionContext]);
    const getRowKey = useCallback(
        (record: Record<string, unknown>, index: number): React.Key | undefined => {
            if (typeof resolvedRowKey === "function") {
                const key = resolvedRowKey(record, index);
                return key == null ? undefined : (key as React.Key);
            }
            const key = record[typeof resolvedRowKey === "string" ? resolvedRowKey : "key"];
            return key == null ? undefined : (key as React.Key);
        },
        [resolvedRowKey]
    );
    const editCell = useCallback(
        (record: Record<string, unknown>, recordIndex: number, dataIndex: string, value: string) => {
            const rows = latestProps.current.dataSource;
            if (!Array.isArray(rows)) return;
            const childrenField = latestProps.current.expandable?.childrenColumnName ?? "children";
            // Filtered records may be clones. Never use a page or sibling index as a global key.
            const targetKey = getRowKey(record, recordIndex);
            const update = (items: Record<string, unknown>[]): Record<string, unknown>[] => {
                for (const [index, item] of items.entries()) {
                    if (item === record || (targetKey !== undefined && getRowKey(item, index) === targetKey)) {
                        const next = items.slice();
                        next[index] = { ...item, [dataIndex]: value };
                        return next;
                    }
                    const children = item[childrenField];
                    if (!Array.isArray(children)) continue;
                    const updated = update(children);
                    if (updated !== children) {
                        const next = items.slice();
                        next[index] = { ...item, [childrenField]: updated };
                        return next;
                    }
                }
                return items;
            };
            const next = update(rows);
            if (next !== rows) latestProps.current.setProps?.({ dataSource: next });
        },
        [getRowKey]
    );
    const lookupPath = useMemo(() => {
        const paths = new Map<unknown, unknown[]>();
        const childrenField = expandable?.childrenColumnName ?? "children";
        const visit = (rows: unknown, base: unknown[]) => {
            if (!Array.isArray(rows)) return;
            rows.forEach((row, index) => {
                if (!row || typeof row !== "object" || Array.isArray(row)) return;
                const path = [...base, index];
                paths.set(row, path);
                if (Array.isArray(row[childrenField])) visit(row[childrenField], [...path, childrenField]);
            });
        };
        // Index the source order only when a cell actually needs a Dash slot.
        let indexed = false;
        return (record: unknown) => {
            if (!indexed) {
                visit(localDataSource, [...componentPath, "props", "dataSource"]);
                indexed = true;
            }
            return paths.get(record);
        };
    }, [componentPath, expandable?.childrenColumnName, localDataSource]);
    const recordPathsRef = useRef(lookupPath);
    recordPathsRef.current = lookupPath;
    const getRecordPath = useCallback((record: Record<string, unknown>) => recordPathsRef.current(record), []);
    const normalizedColumns = useMemo(() => {
        const functionColumns = resolveProp(columns, functionContext);
        const activeFilters = props.filters && typeof props.filters === "object" ? props.filters : undefined;
        return normalizeColumns(
            functionColumns,
            [...componentPath, "props", "columns"],
            { key: getRowKey, emit: (rowAction) => latestProps.current.setProps?.({ rowAction }) },
            editCell,
            activeFilters,
            getRecordPath,
            Array.isArray(visibleColumns) ? new Set(visibleColumns) : undefined
        );
    }, [columns, componentPath, editCell, getRowKey, functionContext, props.filters, getRecordPath, visibleColumns]);
    const sortableColumns = useMemo(() => {
        if (!Array.isArray(columns) || columns.length === 0 || props.components || props.virtual) return null;
        const configs: TableColumnDragConfig[] = [];
        for (const column of columns) {
            const title = column?.title as unknown as {
                namespace?: string;
                type?: string;
                props?: TableColumnDragConfig;
            };
            const titleProps = title?.props;
            if (
                column.children ||
                title?.namespace !== "dash_antd_components" ||
                title.type !== "Sortable" ||
                !titleProps
            )
                return null;
            // Callback-enabled slots and custom handle/feedback compositions retain their public wrapper.
            if (["id", "handle", "asChild", "feedback", "dropAnimation"].some((key) => key in titleProps)) return null;
            configs.push(titleProps);
        }
        if (new Set(configs.map((config) => config.sortableId)).size !== configs.length) return null;
        return configs;
    }, [columns, props.components, props.virtual]);
    const normalizedRowSelection = useMemo(
        () =>
            rowSelection
                ? (() => {
                      const selection = resolveProp(rowSelection, functionContext) as Record<string, unknown>;
                      const renderCell = selection.renderCell;
                      const selections = Array.isArray(selection.selections)
                          ? selection.selections.map((item) => {
                                if (!item || typeof item !== "object") return item;
                                const config = item as Record<string, unknown>;
                                const preset = config.preset;
                                if (preset === "all") return AntdTable.SELECTION_ALL;
                                if (preset === "invert") return AntdTable.SELECTION_INVERT;
                                if (preset === "none") return AntdTable.SELECTION_NONE;
                                if (!["odd", "even"].includes(String(preset))) return item;
                                return {
                                    ...config,
                                    onSelect: (changeableRowKeys: React.Key[]) => {
                                        const next = changeableRowKeys.filter((_, index) =>
                                            preset === "odd" ? index % 2 === 0 : index % 2 === 1
                                        );
                                        if (latestProps.current.eventData?.selectedRows === false) {
                                            latestProps.current.setProps?.({ selectedRowKeys: next });
                                            return;
                                        }
                                        const keys = new Set(next);
                                        const rows = (latestProps.current.dataSource ?? []).filter(
                                            (record, index) =>
                                                record !== null &&
                                                typeof record === "object" &&
                                                !Array.isArray(record) &&
                                                keys.has(getRowKey(record, index) ?? index)
                                        );
                                        latestProps.current.setProps?.({
                                            selectedRowKeys: next,
                                            selectedRows: sanitizeForDash(rows),
                                        });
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
                                    renderCell: (...args: unknown[]) => renderDashSlotAtPath(renderCell(...args)),
                                }
                              : {}),
                          onChange: (keys: React.Key[], rows: unknown[]) =>
                              latestProps.current.setProps?.({
                                  selectedRowKeys: keys,
                                  ...(latestProps.current.eventData?.selectedRows !== false && {
                                      selectedRows: sanitizeForDash(rows),
                                  }),
                              }),
                      };
                  })()
                : undefined,
        [rowSelection, selectedRowKeys, functionContext, getRowKey]
    );
    const normalizedExpandable = useMemo(
        () =>
            expandable
                ? (() => {
                      const expansion = {
                          ...(resolveProp(expandable, functionContext) as Record<string, unknown>),
                      };
                      const expandedRowRender = expansion.expandedRowRender;
                      const expandIcon = expansion.expandIcon;
                      const rowExpandable = expansion.rowExpandable;
                      expansion.columnTitle =
                          typeof expansion.columnTitle === "function"
                              ? normalizeRenderProp(expansion.columnTitle, undefined)
                              : renderDashSlotAtPath(expansion.columnTitle as React.ReactNode, [
                                    ...componentPath,
                                    "props",
                                    "expandable",
                                    "columnTitle",
                                ]);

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
                                    expandedRowRender: (...args: unknown[]) => {
                                        const result = expandedRowRender(...args);
                                        const record = args[0];
                                        const path = recordPathsRef.current(record);
                                        const field =
                                            record && typeof record === "object"
                                                ? Object.entries(record).find(([, value]) => value === result)?.[0]
                                                : undefined;
                                        return renderDashSlotAtPath(
                                            result,
                                            path && field ? [...path, field] : undefined
                                        );
                                    },
                                }
                              : {}),
                          ...(typeof expandIcon === "function"
                              ? {
                                    expandIcon: (...args: unknown[]) => renderDashSlotAtPath(expandIcon(...args)),
                                }
                              : {}),
                          ...(typeof rowExpandable === "function" ? { rowExpandable } : {}),
                          onExpandAll: (expandedAll: boolean) => latestProps.current.setProps?.({ expandedAll }),
                          onExpandedRowsChange: (keys: readonly React.Key[]) =>
                              latestProps.current.setProps?.({
                                  expandedRowKeys: [...keys],
                              }),
                      };
                  })()
                : undefined,
        [expandable, expandedRowKeys, functionContext, componentPath]
    );

    const summaryLayout = summary === undefined ? undefined : getLayoutProps(componentPath).summary;
    const summaryProps =
        summaryLayout &&
        typeof summaryLayout === "object" &&
        "namespace" in summaryLayout &&
        summaryLayout.namespace === "dash_antd_components" &&
        "type" in summaryLayout &&
        summaryLayout.type === "TableSummary" &&
        "props" in summaryLayout &&
        summaryLayout.props &&
        typeof summaryLayout.props === "object"
            ? summaryLayout.props
            : undefined;
    const fixedSummary = summaryProps && "fixed" in summaryProps ? summaryProps.fixed : undefined;
    const summaryFixed =
        typeof fixedSummary === "boolean" || fixedSummary === "top" || fixedSummary === "bottom"
            ? fixedSummary
            : undefined;
    const table = (
        <AntdTable
            ref={tableRef}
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
                    : () => {
                          const content = renderDashSlotAtPath(summary, [...componentPath, "props", "summary"]);
                          // rc-table recognizes fixed summaries by the native Summary element identity.
                          return summaryProps ? (
                              <AntdTable.Summary fixed={summaryFixed}>{content}</AntdTable.Summary>
                          ) : (
                              content
                          );
                      }
            }
            onChange={(paginationInfo, filters, sorter, extra) =>
                setProps?.({
                    paginationInfo: sanitizeForDash(paginationInfo),
                    filters: sanitizeForDash(filters),
                    sorter: sanitizeForDash(sorter),
                    ...(props.eventData?.currentDataSource !== false && {
                        currentDataSource: sanitizeForDash(extra.currentDataSource),
                    }),
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
    return sortableColumns ? (
        <AsyncBoundary
            componentName="Table"
            group="data-display"
            componentProps={props as unknown as Record<string, unknown>}
        >
            <LazyTableSortableColumns
                table={table}
                configs={sortableColumns}
                onOrderChange={(ids) => {
                    if (!columns) return;
                    const byId = new Map(sortableColumns.map((config, index) => [config.sortableId, columns[index]]));
                    const next = ids.map((id, index) => {
                        const column = byId.get(id)!;
                        const title = column.title as unknown as { props: Record<string, unknown> };
                        return { ...column, title: { ...title, props: { ...title.props, index } } };
                    });
                    setProps?.({ columns: next });
                }}
            />
        </AsyncBoundary>
    ) : (
        table
    );
};

export default Table;
