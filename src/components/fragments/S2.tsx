import { Line, Rect } from "@antv/g";
import { DataCell, PivotSheet, S2Event, TableSheet, type S2CellType, type SpreadSheet } from "@antv/s2";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { S2CellInteractionData, S2Props } from "props/extensions/S2";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { isDarkColor } from "utils/theme";
import { resolveStrategyOptions } from "./s2/strategy";
import S2SheetContext from "./s2/context";

const RESERVED_OPTIONS = new Set(["width", "height"]);
const S2_FUNCTION_CONSTRUCTORS = { DataCell, Line, Rect };
const MAX_SELECTED_CELLS = 500;
const S2_CELL_TYPES = [
    "cornerCell",
    "rowCell",
    "colCell",
    "dataCell",
    "seriesNumberCell",
    "mergedCell",
    "axisRowCell",
    "axisColCell",
    "axisCornerCell",
];
const S2_TEXT_SLOTS = ["text", "bolderText", "seriesText", "measureText", "minorText"];

const getDefaultThemeCfg = (name: "dark" | "default", fontFamily: string) => ({
    name,
    theme: Object.fromEntries(
        S2_CELL_TYPES.map((cellType) => [
            cellType,
            Object.fromEntries(S2_TEXT_SLOTS.map((textSlot) => [textSlot, { fontFamily }])),
        ])
    ),
});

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

const normalizeCellEvent = (
    sheet: SpreadSheet,
    eventName: string,
    event: unknown
): S2CellInteractionData | undefined => {
    const target = (event as { target?: unknown } | undefined)?.target;
    if (!target) return undefined;
    const cell = sheet.getCell(target as Parameters<SpreadSheet["getCell"]>[0]);
    const data = normalizeCell(cell);
    return data ? ({ event: eventName, ...data, timestamp: Date.now() } as S2CellInteractionData) : undefined;
};

const normalizeOperation = (data: unknown) => ({ data: sanitizeForDash(data), timestamp: Date.now() });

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
        children,
        dataCfg,
        options = {},
        sheetType = "pivot",
        themeCfg = {},
        clickData: _clickData,
        doubleClickData: _doubleClickData,
        hoverData: _hoverData,
        clear_on_unhover = false,
        selectedData: _selectedData,
        sortData: _sortData,
        filterData: _filterData,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    void [_clickData, _doubleClickData, _hoverData, _selectedData, _sortData, _filterData];

    const rootRef = useRef<HTMLDivElement>(null);
    const sheetRef = useRef<SpreadSheet | null>(null);
    const [sheetInstance, setSheetInstance] = useState<SpreadSheet>();
    const dataCfgRef = useRef(dataCfg);
    const optionsRef = useRef(options);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const hoverKeyRef = useRef<string | null>(null);
    const tokenRef = useRef(token);
    const themeRef = useRef<"dark" | "default">("default");
    const functionContextRef = useRef<Record<string, unknown> | null>(null);
    const appliedDataCfgRef = useRef<S2Props["dataCfg"] | null>(null);
    const appliedOptionsRef = useRef<S2Props["options"] | null>(null);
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
    const instanceSignal = useDeepCompareSignal({ sheetType, themeCfg, defaultTheme, fontFamily: token.fontFamily });
    const dataSignal = useDeepCompareSignal(dataCfg);
    const optionsSignal = useDeepCompareSignal(options);

    dataCfgRef.current = dataCfg;
    optionsRef.current = options;
    setPropsRef.current = setProps;
    clearOnUnhoverRef.current = clear_on_unhover;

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
        setSheetInstance(sheet);
        sheet.setThemeCfg(merge({}, getDefaultThemeCfg(defaultTheme, tokenRef.current.fontFamily), themeCfg) as never);

        const onClick = (payload: unknown) => {
            const data = normalizeCellEvent(sheet, "cell:click", payload);
            if (data) setPropsRef.current?.({ clickData: data });
        };
        const onDoubleClick = (payload: unknown) => {
            const data = normalizeCellEvent(sheet, "cell:doubleClick", payload);
            if (data) setPropsRef.current?.({ doubleClickData: data });
        };
        const onHover = (payload: unknown) => {
            const data = normalizeCellEvent(sheet, "cell:hover", payload);
            if (!data) return;
            const key = JSON.stringify([data.cellType, data.rowIndex, data.colIndex, data.field, data.value]);
            if (key === hoverKeyRef.current) return;
            hoverKeyRef.current = key;
            setPropsRef.current?.({ hoverData: data });
        };
        const onPointerLeave = () => {
            hoverKeyRef.current = null;
            if (clearOnUnhoverRef.current) setPropsRef.current?.({ hoverData: null });
        };
        const onSelection = (cells: S2CellType[]) => {
            const normalizedCells = cells.map(normalizeCell).filter((cell) => cell !== undefined);
            setPropsRef.current?.({
                selectedData: {
                    cells: normalizedCells.slice(0, MAX_SELECTED_CELLS),
                    count: normalizedCells.length,
                    truncated: normalizedCells.length > MAX_SELECTED_CELLS,
                    timestamp: Date.now(),
                },
            });
        };
        const onSort = (payload: unknown) => setPropsRef.current?.({ sortData: normalizeOperation(payload) });
        const onFilter = (payload: unknown) => setPropsRef.current?.({ filterData: normalizeOperation(payload) });

        sheet.on(S2Event.GLOBAL_CLICK, onClick as never);
        sheet.on(S2Event.GLOBAL_DOUBLE_CLICK, onDoubleClick as never);
        sheet.on(S2Event.GLOBAL_HOVER, onHover as never);
        sheet.on(S2Event.GLOBAL_SELECTED, onSelection as never);
        sheet.on(S2Event.RANGE_SORT, onSort as never);
        sheet.on(S2Event.RANGE_FILTER, onFilter as never);
        container.addEventListener("pointerleave", onPointerLeave);

        appliedDataCfgRef.current = dataCfgRef.current;
        appliedOptionsRef.current = optionsRef.current;
        sheet.render().catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to render.`, error));

        const resizeObserver = new ResizeObserver((entries) => {
            const entry = entries[0];
            if (!entry || sheet.destroyed) return;
            const { width: nextWidth, height: nextHeight } = entry.contentRect;
            if (nextWidth > 0 && nextHeight > 0) sheet.changeSheetSize(nextWidth, nextHeight);
        });
        resizeObserver.observe(container);

        return () => {
            resizeObserver.disconnect();
            container.removeEventListener("pointerleave", onPointerLeave);
            sheet.destroy();
            if (sheetRef.current === sheet) {
                sheetRef.current = null;
                setSheetInstance(undefined);
            }
        };
        // instanceSignal intentionally recreates the S2 instance.
    }, [instanceSignal, functionContext]); // eslint-disable-line react-hooks/exhaustive-deps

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
            .catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to update data.`, error));
    }, [dataSignal, functionContext, id, sheetType]);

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
            .catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to update options.`, error));
    }, [optionsSignal, functionContext, id, sheetType]);

    const explicitHeight = style?.height ?? 450;
    const rootStyle = { width: "100%", ...style } as React.CSSProperties;
    delete rootStyle.height;

    return (
        <S2SheetContext.Provider value={sheetInstance}>
            <div
                {...forwardedAttributes}
                id={id}
                className={className}
                style={rootStyle}
                tabIndex={tabIndex}
                role={role}
                dir={dir}
                lang={lang}
                hidden={hidden}
                data-dac-s2-theme={defaultTheme}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
            >
                {children}
                <div ref={rootRef} style={{ width: "100%", height: explicitHeight }} />
            </div>
        </S2SheetContext.Provider>
    );
};

export default S2;
