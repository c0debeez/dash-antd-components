import { Line, Rect } from "@antv/g";
import { DataCell, PivotSheet, S2Event, TableSheet, type S2CellType, type SpreadSheet } from "@antv/s2";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import React, { useEffect, useMemo, useRef } from "react";
import type { S2Props } from "props/s2";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { isDarkColor } from "utils/theme";
import { resolveStrategyOptions } from "./s2/strategy";

const RESERVED_OPTIONS = new Set(["width", "height"]);
const S2_FUNCTION_CONSTRUCTORS = { DataCell, Line, Rect };

const cleanOptions = (options: S2Props["options"] = {}) =>
    Object.fromEntries(Object.entries(options).filter(([name]) => !RESERVED_OPTIONS.has(name)));

const resolveOptions = (options: S2Props["options"] = {}, context: Record<string, unknown>) =>
    resolveProp(cleanOptions(options), context);

const resolveDataCfg = (dataCfg: S2Props["dataCfg"], context: Record<string, unknown>) => resolveProp(dataCfg, context);

const resolveSheetOptions = (
    sheetType: S2Props["sheetType"],
    dataCfg: S2Props["dataCfg"],
    options: S2Props["options"] = {},
    context: Record<string, unknown>
) => {
    const resolvedOptions = resolveOptions(options, context) as Record<string, unknown>;
    return sheetType === "strategy"
        ? resolveStrategyOptions(resolveDataCfg(dataCfg, context) as never, resolvedOptions as never)
        : resolvedOptions;
};

const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const normalizeError = (error: unknown) =>
    error instanceof Error ? { name: error.name, message: error.message } : sanitizeForDash(error);

const compactQuery = (query: unknown) => {
    if (!query || typeof query !== "object" || Array.isArray(query)) return undefined;
    const entries = Object.entries(query).filter(([name, value]) => !name.startsWith("$$") && value !== undefined);
    return entries.length ? Object.fromEntries(entries) : undefined;
};

const normalizeCell = (cell: S2CellType | null | undefined) => {
    if (!cell) return undefined;
    const meta = cell.getMeta() as Record<string, unknown>;
    const field = meta.valueField ?? meta.field;
    const value = meta.fieldValue ?? meta.value;
    const normalized = {
        cellType: cell.cellType,
        rowIndex: meta.rowIndex,
        colIndex: meta.colIndex,
        field,
        value,
        label: cell.getActualText(),
        rowQuery: compactQuery(meta.rowQuery),
        colQuery: compactQuery(meta.colQuery),
        isTotals: meta.isTotals,
    };
    return Object.fromEntries(Object.entries(normalized).filter(([, item]) => item !== undefined));
};

const normalizeCellEvent = (sheet: SpreadSheet, event: unknown) => {
    const target = (event as { target?: unknown } | undefined)?.target;
    if (!target) return undefined;
    const cell = sheet.getCell(target as Parameters<SpreadSheet["getCell"]>[0]);
    return normalizeCell(cell);
};

/** Runtime adapter for @antv/s2. */
const S2 = (props: S2Props) => {
    const { token } = antdTheme.useToken();
    const {
        id,
        className,
        style,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        dataCfg,
        options = {},
        sheetType = "pivot",
        themeCfg = {},
        n_cell_click = 0,
        cellClickData: _cellClickData,
        n_cell_double_click = 0,
        cellDoubleClickData: _cellDoubleClickData,
        n_selection = 0,
        selectionData: _selectionData,
        n_sort = 0,
        sortData: _sortData,
        n_filter = 0,
        filterData: _filterData,
        n_rendered = 0,
        n_error = 0,
        errorData: _errorData,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    void [_cellClickData, _cellDoubleClickData, _selectionData, _sortData, _filterData, _errorData];

    const rootRef = useRef<HTMLDivElement>(null);
    const sheetRef = useRef<SpreadSheet | null>(null);
    const dataCfgRef = useRef(dataCfg);
    const optionsRef = useRef(options);
    const setPropsRef = useRef(setProps);
    const tokenRef = useRef(token);
    const themeRef = useRef<"dark" | "default">("default");
    const functionContextRef = useRef<Record<string, unknown> | null>(null);
    const appliedDataCfgRef = useRef<S2Props["dataCfg"] | null>(null);
    const appliedOptionsRef = useRef<S2Props["options"] | null>(null);
    const eventCountsRef = useRef({
        n_cell_click,
        n_cell_double_click,
        n_selection,
        n_sort,
        n_filter,
        n_rendered,
        n_error,
    });
    const defaultTheme = isDarkColor(token.colorBgBase) ? "dark" : "default";
    tokenRef.current = token;
    themeRef.current = defaultTheme;
    if (!functionContextRef.current) {
        functionContextRef.current = {
            ...S2_FUNCTION_CONSTRUCTORS,
            get token() {
                return tokenRef.current;
            },
            get theme() {
                return themeRef.current;
            },
        };
    }
    const functionContext = functionContextRef.current;
    const instanceSignal = useDeepCompareSignal({ sheetType, themeCfg, defaultTheme });
    const dataSignal = useDeepCompareSignal(dataCfg);
    const optionsSignal = useDeepCompareSignal(options);

    dataCfgRef.current = dataCfg;
    optionsRef.current = options;
    setPropsRef.current = setProps;
    eventCountsRef.current.n_cell_click = Math.max(eventCountsRef.current.n_cell_click, n_cell_click);
    eventCountsRef.current.n_cell_double_click = Math.max(
        eventCountsRef.current.n_cell_double_click,
        n_cell_double_click
    );
    eventCountsRef.current.n_selection = Math.max(eventCountsRef.current.n_selection, n_selection);
    eventCountsRef.current.n_sort = Math.max(eventCountsRef.current.n_sort, n_sort);
    eventCountsRef.current.n_filter = Math.max(eventCountsRef.current.n_filter, n_filter);
    eventCountsRef.current.n_rendered = Math.max(eventCountsRef.current.n_rendered, n_rendered);
    eventCountsRef.current.n_error = Math.max(eventCountsRef.current.n_error, n_error);

    const emitOutput = React.useCallback(
        (
            counter:
                | "n_cell_click"
                | "n_cell_double_click"
                | "n_selection"
                | "n_sort"
                | "n_filter"
                | "n_rendered"
                | "n_error",
            dataProp?:
                "cellClickData" | "cellDoubleClickData" | "selectionData" | "sortData" | "filterData" | "errorData",
            data?: unknown
        ) => {
            const nextCount = eventCountsRef.current[counter] + 1;
            eventCountsRef.current[counter] = nextCount;
            const updates: Record<string, unknown> = {
                [counter]: nextCount,
            };
            const normalized = data === undefined ? undefined : sanitizeForDash(data);
            if (dataProp && normalized !== undefined) updates[dataProp] = normalized;
            setPropsRef.current?.(updates);
        },
        []
    );

    const forwardedAttributes = useMemo(
        () =>
            Object.fromEntries(
                Object.entries(otherProps).filter(
                    ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
                )
            ),
        [otherProps]
    );

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const width = Math.max(container.clientWidth, 1);
        const height = Math.max(container.clientHeight, 1);
        const Sheet = sheetType === "table" ? TableSheet : PivotSheet;
        const sheet = new Sheet(
            container,
            resolveDataCfg(dataCfgRef.current, functionContext) as never,
            {
                ...resolveSheetOptions(sheetType, dataCfgRef.current, optionsRef.current, functionContext),
                width,
                height,
            } as never
        );
        sheetRef.current = sheet;
        sheet.setThemeCfg({ name: defaultTheme, ...themeCfg } as never);

        const onClick = (payload: unknown) => {
            const data = normalizeCellEvent(sheet, payload);
            if (data) emitOutput("n_cell_click", "cellClickData", data);
        };
        const onDoubleClick = (payload: unknown) => {
            const data = normalizeCellEvent(sheet, payload);
            if (data) emitOutput("n_cell_double_click", "cellDoubleClickData", data);
        };
        const onSelection = (cells: S2CellType[]) =>
            emitOutput("n_selection", "selectionData", cells.map(normalizeCell).filter(Boolean));
        const onSort = (payload: unknown) => emitOutput("n_sort", "sortData", payload);
        const onFilter = (payload: unknown) => emitOutput("n_filter", "filterData", payload);
        const onRendered = () => emitOutput("n_rendered");

        sheet.on(S2Event.GLOBAL_CLICK, onClick as never);
        sheet.on(S2Event.GLOBAL_DOUBLE_CLICK, onDoubleClick as never);
        sheet.on(S2Event.GLOBAL_SELECTED, onSelection as never);
        sheet.on(S2Event.RANGE_SORTED, onSort as never);
        sheet.on(S2Event.RANGE_FILTERED, onFilter as never);
        sheet.on(S2Event.LAYOUT_AFTER_RENDER, onRendered);

        appliedDataCfgRef.current = dataCfgRef.current;
        appliedOptionsRef.current = optionsRef.current;
        sheet.render().catch((error) => emitOutput("n_error", "errorData", normalizeError(error)));

        const resizeObserver = new ResizeObserver((entries) => {
            const entry = entries[0];
            if (!entry || sheet.destroyed) return;
            const { width: nextWidth, height: nextHeight } = entry.contentRect;
            if (nextWidth > 0 && nextHeight > 0) sheet.changeSheetSize(nextWidth, nextHeight);
        });
        resizeObserver.observe(container);

        return () => {
            resizeObserver.disconnect();
            sheet.destroy();
            if (sheetRef.current === sheet) sheetRef.current = null;
        };
        // instanceSignal intentionally recreates the S2 instance.
    }, [instanceSignal, emitOutput, functionContext]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const sheet = sheetRef.current;
        if (!sheet || sheet.destroyed || isEqual(appliedDataCfgRef.current, dataCfgRef.current)) return;
        sheet.setDataCfg(resolveDataCfg(dataCfgRef.current, functionContext) as never, true);
        if (sheetType === "strategy") {
            const container = rootRef.current;
            sheet.setOptions(
                {
                    ...resolveSheetOptions(sheetType, dataCfgRef.current, optionsRef.current, functionContext),
                    width: Math.max(container?.clientWidth ?? 1, 1),
                    height: Math.max(container?.clientHeight ?? 1, 1),
                } as never,
                true
            );
        }
        sheet
            .render({ reloadData: true })
            .then(() => {
                appliedDataCfgRef.current = dataCfgRef.current;
            })
            .catch((error) => emitOutput("n_error", "errorData", normalizeError(error)));
    }, [dataSignal, emitOutput, functionContext, sheetType]);

    useEffect(() => {
        const sheet = sheetRef.current;
        if (!sheet || sheet.destroyed || isEqual(appliedOptionsRef.current, optionsRef.current)) return;
        const container = rootRef.current;
        sheet.setOptions(
            {
                ...resolveSheetOptions(sheetType, dataCfgRef.current, optionsRef.current, functionContext),
                width: Math.max(container?.clientWidth ?? 1, 1),
                height: Math.max(container?.clientHeight ?? 1, 1),
            } as never,
            true
        );
        sheet
            .render()
            .then(() => {
                appliedOptionsRef.current = optionsRef.current;
            })
            .catch((error) => emitOutput("n_error", "errorData", normalizeError(error)));
    }, [optionsSignal, emitOutput, functionContext, sheetType]);

    const explicitHeight = style?.height ?? 450;
    const rootStyle = { width: "100%", height: explicitHeight, ...style } as React.CSSProperties;

    return (
        <div
            {...forwardedAttributes}
            id={id}
            ref={rootRef}
            className={className}
            style={rootStyle}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dac-s2-theme={defaultTheme}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default S2;
