import React, { createContext, useContext, useMemo, useState } from "react";
import { DragOverlay, useDragDropMonitor } from "@dnd-kit/react";
import { useSortable } from "@dnd-kit/react/sortable";
import antdTheme from "antd/es/theme";
import ConfigProvider from "antd/es/config-provider";
import type { SortableProps } from "props/extensions/DndKit";
import { renderDashSlot } from "utils/antd";
import "./DndKit.css";

export type TableColumnDragConfig = Pick<
    SortableProps,
    "sortableId" | "group" | "type" | "accept" | "disabled" | "data" | "transition"
> & {
    children?: React.ReactNode;
};
type DragState = { active: string | number | null; over: string | number | null };
const Context = createContext({
    state: { active: null, over: null } as DragState,
    ids: [] as Array<string | number>,
    fill: "",
    border: "",
    rtl: false,
});

const cellStyle = (context: React.ContextType<typeof Context>, id: string | number): React.CSSProperties => {
    const { state, ids, fill, border, rtl } = context;
    if (state.active === id) return { backgroundColor: fill, opacity: 0.5 };
    if (state.active === null || state.over !== id || state.active === state.over) return {};
    const after = ids.indexOf(id) > ids.indexOf(state.active);
    return {
        backgroundImage: `repeating-linear-gradient(to bottom, ${border} 0 3px, transparent 3px 6px)`,
        backgroundSize: "1px 100%",
        backgroundRepeat: "no-repeat",
        backgroundPosition: after !== rtl ? "right" : "left",
    };
};

interface CellProps extends React.HTMLAttributes<HTMLTableCellElement> {
    dragConfig?: TableColumnDragConfig;
    dragIndex: number;
}

const SortableHeaderCell = ({
    dragConfig,
    dragIndex,
    style,
    ...props
}: CellProps & { dragConfig: TableColumnDragConfig }) => {
    const context = useContext(Context);
    const { sortableId, group, type, accept, disabled, data, transition } = dragConfig;
    const { ref, isDragging } = useSortable({
        group,
        type,
        accept,
        disabled,
        data,
        transition,
        id: sortableId,
        index: dragIndex,
    });
    return (
        <th
            {...props}
            ref={ref}
            data-dnd-sortable={sortableId}
            data-dnd-state={isDragging ? "dragging" : "idle"}
            tabIndex={disabled === true || (typeof disabled === "object" && disabled.draggable) ? -1 : 0}
            style={{ ...style, cursor: "move", userSelect: "none", ...cellStyle(context, sortableId) }}
        />
    );
};

const HeaderCell = ({ dragConfig, dragIndex, ...props }: CellProps) =>
    dragConfig ? <SortableHeaderCell {...props} dragConfig={dragConfig} dragIndex={dragIndex} /> : <th {...props} />;

const BodyCell = ({ dragConfig, dragIndex, style, ...props }: CellProps) => {
    void dragIndex;
    const context = useContext(Context);
    return <td {...props} style={{ ...style, ...(dragConfig ? cellStyle(context, dragConfig.sortableId) : {}) }} />;
};

/** Bridge the drop-to-Dash commit without letting optimistic DOM sorting split headers from cells. */
const TableSortableColumns = ({
    table,
    configs,
    onOrderChange,
}: {
    table: React.ReactElement;
    configs: TableColumnDragConfig[];
    onOrderChange: (ids: Array<string | number>) => void;
}) => {
    const { token } = antdTheme.useToken();
    const { direction } = useContext(ConfigProvider.ConfigContext);
    const tableProps = table.props as { columns: Array<Record<string, unknown>>; components?: Record<string, unknown> };
    const [state, setState] = useState<DragState>({ active: null, over: null });
    const [drag, setDrag] = useState<{
        configs: TableColumnDragConfig[];
        columns: Array<Record<string, unknown>>;
    } | null>(null);
    const [pending, setPending] = useState<{
        basis: TableColumnDragConfig[];
        ids: Array<string | number>;
    } | null>(null);
    const displayedConfigs = drag?.configs ?? configs;
    const displayedColumns = drag?.columns ?? tableProps.columns;
    // A new columns prop acknowledges the drop or explicitly replaces the local order.
    const ids = useMemo(
        () => (pending?.basis === displayedConfigs ? pending.ids : displayedConfigs.map((config) => config.sortableId)),
        [displayedConfigs, pending]
    );
    useDragDropMonitor({
        onDragStart(event) {
            const id = event.operation.source?.id;
            if (id !== undefined && ids.includes(id)) {
                setDrag({ configs, columns: tableProps.columns });
                setState({ active: id, over: id });
            }
        },
        onDragOver(event) {
            const active = event.operation.source?.id;
            if (active === undefined || !ids.includes(active)) return;
            // Cancel only optimistic DOM mutation; the provider still receives the final event.
            event.preventDefault();
            const target = event.operation.target?.id;
            const over = target !== undefined && ids.includes(target) ? target : null;
            setState((previous) =>
                previous.active === active && previous.over === over ? previous : { active, over }
            );
        },
        onDragEnd(event) {
            const source = event.operation.source?.id;
            const target = event.operation.target?.id;
            const unchanged = drag?.configs === configs;
            setDrag(null);
            if (unchanged && !event.canceled && source !== undefined && target !== undefined) {
                const from = ids.indexOf(source);
                const to = ids.indexOf(target);
                if (from >= 0 && to >= 0 && from !== to) {
                    const next = [...ids];
                    next.splice(to, 0, next.splice(from, 1)[0]);
                    setPending({ basis: configs, ids: next });
                    onOrderChange(next);
                }
            }
            setState({ active: null, over: null });
        },
    });
    const context = useMemo(
        () => ({
            state,
            ids,
            fill: token.colorFillSecondary,
            border: token.colorTextTertiary,
            rtl: direction === "rtl",
        }),
        [direction, ids, state, token.colorFillSecondary, token.colorTextTertiary]
    );
    const columns = useMemo(() => {
        const indices = new Map(displayedConfigs.map((config, index) => [config.sortableId, index]));
        return ids.map((id, index) => {
            const originalIndex = indices.get(id)!;
            const column = displayedColumns[originalIndex];
            const config = displayedConfigs[originalIndex];
            const attach =
                (original: unknown) =>
                (...args: unknown[]) => ({
                    ...(typeof original === "function" ? original(...args) : {}),
                    dragConfig: config,
                    dragIndex: index,
                });
            return {
                ...column,
                title: renderDashSlot(config.children),
                onHeaderCell: attach(column.onHeaderCell),
                onCell: attach(column.onCell),
            };
        });
    }, [displayedConfigs, ids, displayedColumns]);
    const components = useMemo(
        () => ({
            ...tableProps.components,
            header: { ...(tableProps.components?.header as object), cell: HeaderCell },
            body: { ...(tableProps.components?.body as object), cell: BodyCell },
        }),
        [tableProps.components]
    );
    const active = displayedConfigs.find((config) => config.sortableId === state.active);
    return (
        <Context.Provider value={context}>
            {React.cloneElement(table, { columns, components })}
            <DragOverlay
                disabled={(source) => !source || !ids.includes(source.id)}
                dropAnimation={null}
                style={{
                    backgroundColor: token.colorBgElevated,
                    color: token.colorText,
                    padding: token.padding,
                    boxSizing: "border-box",
                    boxShadow: token.boxShadowSecondary,
                    pointerEvents: "none",
                }}
            >
                {active ? renderDashSlot(active.children) : null}
            </DragOverlay>
        </Context.Provider>
    );
};

export default TableSortableColumns;
