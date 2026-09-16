import { Line, Rect } from "@antv/g";
import {
    DataCell,
    generatePalette,
    getPalette,
    PivotSheet,
    S2Event,
    TableSheet,
    type S2CellType,
    type SpreadSheet,
    type ThemeCfg,
    type ThemeName,
} from "@antv/s2";
import { Spin, theme as antdTheme } from "antd";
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
const S2_THEME_NAMES = new Set<ThemeName>(["default", "colorful", "gray", "dark"]);

const getDefaultThemeCfg = (name: "dark" | "default", fontFamily: string) => ({
    name,
    theme: Object.fromEntries(
        S2_CELL_TYPES.map((cellType) => [
            cellType,
            Object.fromEntries(S2_TEXT_SLOTS.map((textSlot) => [textSlot, { fontFamily }])),
        ])
    ),
});

const getThemeCfg = (
    defaultTheme: "dark" | "default",
    fontFamily: string,
    themeCfg: S2Props["themeCfg"] = {},
    themeColor?: string | null
) => {
    const configured = merge({}, getDefaultThemeCfg(defaultTheme, fontFamily), themeCfg) as ThemeCfg;
    if (themeColor && !themeCfg.palette) {
        const name = configured.name && S2_THEME_NAMES.has(configured.name) ? configured.name : defaultTheme;
        configured.palette = generatePalette({ ...getPalette(name), brandColor: themeColor });
    }
    return configured;
};

const resolveOptions = (options: S2Props["options"] = {}, context: Record<string, unknown>) =>
    resolveProp(options, context);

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

type ResolvedAdaptive = {
    enabled: boolean;
    width: boolean;
    height: boolean;
    getContainer?: () => HTMLElement;
};

const resolveAdaptive = (adaptive: S2Props["adaptive"], context: Record<string, unknown>): ResolvedAdaptive => {
    if (!adaptive) return { enabled: false, width: false, height: false };
    if (adaptive === true) return { enabled: true, width: true, height: false };

    const resolved = resolveProp(adaptive, context) as {
        width?: boolean;
        height?: boolean;
        getContainer?: () => HTMLElement;
    };
    return {
        enabled: true,
        width: resolved.width ?? true,
        height: resolved.height ?? true,
        getContainer: resolved.getContainer,
    };
};

const getAdaptiveContainer = (container: HTMLElement, adaptive: ResolvedAdaptive) => {
    const candidate = adaptive.getContainer?.();
    return candidate instanceof HTMLElement ? candidate : container;
};

const getPositiveSize = (value: unknown, fallback: number) =>
    typeof value === "number" && Number.isFinite(value) && value > 0 ? value : Math.max(fallback, 1);

const getRuntimeSheetOptions = (
    sheetType: S2Props["sheetType"],
    dataCfg: S2Props["dataCfg"],
    options: S2Props["options"],
    context: Record<string, unknown>,
    container: HTMLElement,
    adaptiveValue: S2Props["adaptive"]
) => {
    const resolvedOptions = resolveSheetOptions(sheetType, dataCfg, options, context);
    const adaptive = resolveAdaptive(adaptiveValue, context);
    const adaptiveContainer = getAdaptiveContainer(container, adaptive);
    return {
        ...resolvedOptions,
        width: adaptive.width
            ? Math.max(adaptiveContainer.clientWidth, 1)
            : getPositiveSize(resolvedOptions.width, container.clientWidth),
        height: adaptive.height
            ? Math.max(adaptiveContainer.clientHeight, 1)
            : getPositiveSize(resolvedOptions.height, container.clientHeight),
    };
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
        adaptive,
        loading = false,
        sheetType = "pivot",
        themeCfg = {},
        themeColor,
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
    const adaptiveRef = useRef(adaptive);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const hoverKeyRef = useRef<string | null>(null);
    const tokenRef = useRef(token);
    const themeRef = useRef<"dark" | "default">("default");
    const functionContextRef = useRef<Record<string, unknown> | null>(null);
    const appliedDataCfgRef = useRef<S2Props["dataCfg"] | null>(null);
    const appliedOptionsRef = useRef<S2Props["options"] | null>(null);
    const appliedThemeCfgRef = useRef<ThemeCfg | null>(null);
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
    const resolvedThemeCfg = getThemeCfg(defaultTheme, token.fontFamily, themeCfg, themeColor);
    const resolvedThemeCfgRef = useRef(resolvedThemeCfg);
    resolvedThemeCfgRef.current = resolvedThemeCfg;
    const instanceSignal = useDeepCompareSignal({ sheetType });
    const themeSignal = useDeepCompareSignal(resolvedThemeCfg);
    const dataSignal = useDeepCompareSignal(dataCfg);
    const optionsSignal = useDeepCompareSignal(options);
    const adaptiveSignal = useDeepCompareSignal(adaptive);

    dataCfgRef.current = dataCfg;
    optionsRef.current = options;
    adaptiveRef.current = adaptive;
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

        const Sheet = sheetType === "table" ? TableSheet : PivotSheet;
        const sheet = new Sheet(
            container,
            resolveDataCfg(dataCfgRef.current, functionContext) as never,
            getRuntimeSheetOptions(
                sheetType,
                dataCfgRef.current,
                optionsRef.current,
                functionContext,
                container,
                adaptiveRef.current
            ) as never
        );
        sheetRef.current = sheet;
        setSheetInstance(sheet);
        sheet.setThemeCfg(resolvedThemeCfgRef.current);
        appliedThemeCfgRef.current = resolvedThemeCfgRef.current;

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
        const onReset = () => setPropsRef.current?.({ selectedData: null });
        const onSort = (payload: unknown) => setPropsRef.current?.({ sortData: normalizeOperation(payload) });
        const onFilter = (payload: unknown) => setPropsRef.current?.({ filterData: normalizeOperation(payload) });

        sheet.on(S2Event.GLOBAL_CLICK, onClick as never);
        sheet.on(S2Event.GLOBAL_DOUBLE_CLICK, onDoubleClick as never);
        sheet.on(S2Event.GLOBAL_HOVER, onHover as never);
        sheet.on(S2Event.GLOBAL_SELECTED, onSelection as never);
        sheet.on(S2Event.GLOBAL_RESET, onReset);
        sheet.on(S2Event.RANGE_SORT, onSort as never);
        sheet.on(S2Event.RANGE_FILTER, onFilter as never);
        container.addEventListener("pointerleave", onPointerLeave);

        appliedDataCfgRef.current = dataCfgRef.current;
        appliedOptionsRef.current = optionsRef.current;
        sheet.render().catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to render.`, error));

        return () => {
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
        const container = rootRef.current;
        if (!sheet || !container || sheet.destroyed) return undefined;

        const resolvedAdaptive = resolveAdaptive(adaptiveRef.current, functionContext);
        const observedContainer = getAdaptiveContainer(container, resolvedAdaptive);
        const configuredOptions = resolveSheetOptions(
            sheetType,
            dataCfgRef.current,
            optionsRef.current,
            functionContext
        );
        let animationFrame: number | undefined;
        const resize = () => {
            if (sheet.destroyed) return;
            const nextWidth = resolvedAdaptive.width
                ? Math.max(observedContainer.clientWidth, 1)
                : getPositiveSize(configuredOptions.width, container.clientWidth);
            const nextHeight = resolvedAdaptive.height
                ? Math.max(observedContainer.clientHeight, 1)
                : getPositiveSize(configuredOptions.height, container.clientHeight);
            if (nextWidth === sheet.options.width && nextHeight === sheet.options.height) return;
            sheet.changeSheetSize(nextWidth, nextHeight);
            sheet.render(false).catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to resize.`, error));
        };
        resize();
        if (!resolvedAdaptive.enabled || (!resolvedAdaptive.width && !resolvedAdaptive.height)) return undefined;

        const scheduleResize = () => {
            if (animationFrame !== undefined) cancelAnimationFrame(animationFrame);
            animationFrame = requestAnimationFrame(resize);
        };
        const resizeObserver = new ResizeObserver(scheduleResize);
        resizeObserver.observe(observedContainer, { box: "border-box" });

        return () => {
            resizeObserver.disconnect();
            if (animationFrame !== undefined) cancelAnimationFrame(animationFrame);
        };
    }, [adaptiveSignal, functionContext, id, instanceSignal, sheetType]);

    useEffect(() => {
        const sheet = sheetRef.current;
        const nextThemeCfg = resolvedThemeCfgRef.current;
        if (!sheet || sheet.destroyed || isEqual(appliedThemeCfgRef.current, nextThemeCfg)) return;
        sheet.setThemeCfg(nextThemeCfg);
        sheet
            .render(false)
            .then(() => {
                appliedThemeCfgRef.current = nextThemeCfg;
            })
            .catch((error) => console.error(`S2${id ? ` "${id}"` : ""} failed to update theme.`, error));
    }, [themeSignal, id]);

    useEffect(() => {
        const sheet = sheetRef.current;
        if (!sheet || sheet.destroyed || isEqual(appliedDataCfgRef.current, dataCfgRef.current)) return;
        sheet.setDataCfg(resolveDataCfg(dataCfgRef.current, functionContext) as never, true);
        if (sheetType === "strategy") {
            const container = rootRef.current;
            sheet.setOptions(
                {
                    ...(container
                        ? getRuntimeSheetOptions(
                              sheetType,
                              dataCfgRef.current,
                              optionsRef.current,
                              functionContext,
                              container,
                              adaptiveRef.current
                          )
                        : {}),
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
                ...(container
                    ? getRuntimeSheetOptions(
                          sheetType,
                          dataCfgRef.current,
                          optionsRef.current,
                          functionContext,
                          container,
                          adaptiveRef.current
                      )
                    : {}),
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

    const explicitHeight = style?.height ?? options?.height ?? 450;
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
                data-dac-s2-theme={resolvedThemeCfg.name ?? defaultTheme}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
            >
                {children}
                <Spin spinning={loading} classNames={{ root: "dac-s2-loading" }}>
                    <div ref={rootRef} style={{ width: "100%", height: explicitHeight }} />
                </Spin>
            </div>
        </S2SheetContext.Provider>
    );
};

export default S2;
