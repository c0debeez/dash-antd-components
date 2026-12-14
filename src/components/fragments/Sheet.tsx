import { Line, Rect } from "@antv/g";
import {
    DataCell,
    ColCell,
    drawCustomContent,
    generatePalette,
    getPalette,
    PivotSheet,
    S2Event,
    TableSheet,
    type S2CellType,
    type SpreadSheet,
    type ThemeCfg,
    type ThemeName,
    type ViewMeta,
} from "@antv/s2";
import { Spin, theme as antdTheme, type GlobalToken } from "antd";
import cloneDeep from "lodash/cloneDeep";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { SheetCellData, SheetProps } from "props/extensions/Sheet";
import { sanitizeForDash } from "utils/antd";
import { useDashEventPublisher } from "utils/dashEvents";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { resolveStrategyOptions } from "./sheet/strategy";
import { resolveSheetThemeFonts } from "./sheet/fonts";
import SheetContext from "./sheet/context";

const S2_FUNCTION_CONSTRUCTORS = { ColCell, DataCell, Line, Rect };
const MAX_SELECTED_CELLS = 500;
const EMPTY_THEME_CFG: NonNullable<SheetProps["themeCfg"]> = {};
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
const S2_HEADER_CELL_TYPES = new Set(["cornerCell", "colCell", "seriesNumberCell", "axisColCell", "axisCornerCell"]);
const S2_DATA_CELL_TYPES = new Set(["dataCell", "mergedCell"]);

const getTokenThemeName = (token: GlobalToken): "dark" | "default" =>
    getVisualizationColorScheme(token) === "dark" ? "dark" : "default";

class GridAnalysisDataCell extends DataCell {
    public drawTextShape() {
        if (this.isMultiData()) return drawCustomContent(this);
        return super.drawTextShape();
    }
}

const getGridAnalysisOptions = () => ({
    dataCell: (viewMeta: ViewMeta, spreadsheet: SpreadSheet) => new GridAnalysisDataCell(viewMeta, spreadsheet),
    showDefaultHeaderActionIcon: false,
    style: { colCell: { hideValue: true } },
});

const getGridAnalysisThemeCfg = (token: GlobalToken): ThemeCfg => ({
    theme: {
        dataCell: {
            text: { textAlign: "left" },
            bolderText: { textAlign: "left", fontWeight: token.fontWeightStrong },
            minorText: { textAlign: "left", fill: token.colorTextSecondary },
            derivedMeasureText: {
                mainUp: token.colorError,
                mainDown: token.colorSuccess,
                minorUp: token.colorError,
                minorDown: token.colorSuccess,
            },
        },
    },
});

const getFontThemeCfg = (name: ThemeName, fontFamily: string): ThemeCfg => ({
    name,
    theme: Object.fromEntries(
        S2_CELL_TYPES.map((cellType) => [
            cellType,
            Object.fromEntries(S2_TEXT_SLOTS.map((textSlot) => [textSlot, { fontFamily }])),
        ])
    ),
});

const getDefaultThemeCfg = (token: GlobalToken): ThemeCfg => {
    const name = getTokenThemeName(token);
    const textTheme = {
        fill: token.colorText,
        fontFamily: token.fontFamily,
        fontSize: token.fontSizeSM,
        opacity: 1,
        linkTextFill: token.colorLink,
    };
    const bolderTextTheme = {
        ...textTheme,
        fill: token.colorTextHeading,
        fontWeight: token.fontWeightStrong,
    };
    const headerTextTheme = {
        ...textTheme,
        fill: token.colorTextLightSolid,
    };
    const headerBolderTextTheme = {
        ...headerTextTheme,
        fontWeight: token.fontWeightStrong,
    };
    const interactionState = {
        hover: { backgroundColor: token.controlItemBgHover, backgroundOpacity: 0.6 },
        hoverFocus: {
            backgroundColor: token.controlItemBgHover,
            backgroundOpacity: 0.6,
            borderColor: token.colorPrimary,
            borderWidth: token.lineWidth,
            borderOpacity: 1,
        },
        selected: {
            backgroundColor: token.controlItemBgActive,
            backgroundOpacity: 0.6,
            borderColor: token.colorPrimary,
        },
        allSelected: {
            backgroundColor: token.controlItemBgActive,
            backgroundOpacity: 0.6,
            borderColor: token.colorPrimary,
        },
        rowCellBrushSelected: { backgroundColor: token.controlItemBgActive, backgroundOpacity: 0.6 },
        colCellBrushSelected: { backgroundColor: token.controlItemBgActive, backgroundOpacity: 0.6 },
        dataCellBrushSelected: { backgroundColor: token.controlItemBgActive, backgroundOpacity: 0.6 },
        unselected: { backgroundOpacity: 0.3, textOpacity: 0.3, opacity: 0.3 },
        prepareSelect: {
            borderColor: token.colorPrimary,
            borderWidth: token.lineWidth,
            borderOpacity: 1,
        },
        searchResult: { backgroundColor: token.colorInfoBg, backgroundOpacity: 1 },
        highlight: { backgroundColor: token.colorWarningBg, backgroundOpacity: 1 },
    };
    const headerInteractionState = {
        hover: { backgroundColor: token.colorPrimaryHover, backgroundOpacity: 1 },
        hoverFocus: {
            backgroundColor: token.colorPrimaryHover,
            backgroundOpacity: 1,
            borderColor: token.colorTextLightSolid,
            borderWidth: token.lineWidth,
            borderOpacity: 1,
        },
        selected: {
            backgroundColor: token.colorPrimaryActive,
            backgroundOpacity: 1,
            borderColor: token.colorTextLightSolid,
        },
        allSelected: {
            backgroundColor: token.colorPrimaryActive,
            backgroundOpacity: 1,
            borderColor: token.colorTextLightSolid,
        },
        rowCellBrushSelected: { backgroundColor: token.colorPrimaryActive, backgroundOpacity: 1 },
        colCellBrushSelected: { backgroundColor: token.colorPrimaryActive, backgroundOpacity: 1 },
        dataCellBrushSelected: { backgroundColor: token.colorPrimaryActive, backgroundOpacity: 1 },
        unselected: { backgroundOpacity: 0.3, textOpacity: 0.3, opacity: 0.3 },
        prepareSelect: {
            borderColor: token.colorTextLightSolid,
            borderWidth: token.lineWidth,
            borderOpacity: 1,
        },
        searchResult: { backgroundColor: token.colorInfo, backgroundOpacity: 1 },
        highlight: { backgroundColor: token.colorWarning, backgroundOpacity: 1 },
    };
    const miniChart = {
        line: {
            point: { fill: token.colorPrimary, opacity: 1 },
            linkLine: { fill: token.colorPrimary, opacity: 0.6 },
        },
        bar: { fill: token.colorPrimary, opacity: 1 },
        bullet: {
            comparativeMeasure: { fill: token.colorText, opacity: 0.25 },
            rangeColors: {
                good: token.colorSuccess,
                satisfactory: token.colorWarning,
                bad: token.colorError,
            },
            backgroundColor: token.colorFillSecondary,
        },
        interval: { fill: token.colorPrimary },
    };

    return {
        name,
        palette: generatePalette({ ...getPalette(name), brandColor: token.colorPrimary }),
        theme: {
            ...Object.fromEntries(
                S2_CELL_TYPES.map((cellType) => {
                    const header = S2_HEADER_CELL_TYPES.has(cellType);
                    const currentTextTheme = header ? headerTextTheme : textTheme;
                    return [
                        cellType,
                        {
                            cell: {
                                backgroundColor: header ? token.colorPrimary : token.colorBgContainer,
                                crossBackgroundColor: header ? token.colorPrimary : token.colorBgContainer,
                                backgroundColorOpacity: 1,
                                horizontalBorderColor: header ? token.colorPrimaryBorder : token.colorBorderSecondary,
                                horizontalBorderColorOpacity: 1,
                                horizontalBorderWidth: token.lineWidth,
                                verticalBorderColor: header ? token.colorPrimaryBorder : token.colorBorderSecondary,
                                verticalBorderColorOpacity: 1,
                                verticalBorderWidth: token.lineWidth,
                                borderDash: [],
                                padding: {
                                    top: token.paddingSM,
                                    right: token.paddingSM,
                                    bottom: token.paddingSM,
                                    left: token.paddingSM,
                                },
                                interactionState: header ? headerInteractionState : interactionState,
                            },
                            text: currentTextTheme,
                            bolderText: header ? headerBolderTextTheme : bolderTextTheme,
                            seriesText: currentTextTheme,
                            measureText: currentTextTheme,
                            minorText: {
                                ...currentTextTheme,
                                fill: header ? token.colorTextLightSolid : token.colorTextSecondary,
                            },
                            derivedMeasureText: {
                                mainUp: token.colorError,
                                mainDown: token.colorSuccess,
                                minorUp: token.colorError,
                                minorDown: token.colorSuccess,
                            },
                            icon: { fill: header ? token.colorTextLightSolid : token.colorTextSecondary },
                            ...(S2_DATA_CELL_TYPES.has(cellType) ? { miniChart } : {}),
                        },
                    ];
                })
            ),
            background: { color: token.colorBgContainer, opacity: 1 },
            resizeArea: {
                background: token.colorBgContainer,
                backgroundOpacity: 0,
                guideLineColor: token.colorPrimary,
                guideLineDisableColor: token.colorTextDisabled,
                interactionState: {
                    hover: { backgroundColor: token.colorPrimary, backgroundOpacity: 1 },
                },
            },
            scrollBar: {
                trackColor: token.colorFillQuaternary,
                thumbColor: token.colorFillSecondary,
                thumbHoverColor: token.colorFill,
            },
            splitLine: {
                horizontalBorderColor: token.colorBorderSecondary,
                horizontalBorderColorOpacity: 1,
                verticalBorderColor: token.colorBorderSecondary,
                verticalBorderColorOpacity: 1,
                showShadow: true,
                shadowColors: {
                    left: token.colorSplit,
                    right: "rgba(0,0,0,0)",
                },
            },
            prepareSelectMask: {
                backgroundColor: token.colorPrimaryBg,
                backgroundOpacity: 0.3,
                borderColor: token.colorPrimary,
                borderWidth: token.lineWidth,
                borderOpacity: 1,
            },
            empty: {
                icon: { fill: token.colorTextDisabled },
                description: {
                    fill: token.colorTextSecondary,
                    fontFamily: token.fontFamily,
                    fontSize: token.fontSizeSM,
                    opacity: 1,
                },
            },
            preview: {
                overlay: { backgroundColor: token.colorBgMask },
                mediaContainer: {
                    backgroundColor: token.colorBgElevated,
                    border: `${token.lineWidth}px ${token.lineType} ${token.colorBorderSecondary}`,
                    borderRadius: `${token.borderRadiusLG}px`,
                    boxShadow: token.boxShadowSecondary,
                },
            },
        },
    };
};

const getThemeCfg = (token: GlobalToken, themeCfg: SheetProps["themeCfg"] = {}, themeColor?: string | null) => {
    const defaultTheme: ThemeName = "default";
    const useTokenTheme = !themeCfg.name || themeCfg.name === defaultTheme;
    const baseTheme = useTokenTheme ? getDefaultThemeCfg(token) : getFontThemeCfg(themeCfg.name, token.fontFamily);
    const configured = merge({}, baseTheme, themeCfg) as ThemeCfg;
    if (useTokenTheme) configured.name = getTokenThemeName(token);
    const brandColor = themeColor ?? (useTokenTheme ? token.colorPrimary : undefined);
    if (brandColor && !themeCfg.palette) {
        const name = configured.name && S2_THEME_NAMES.has(configured.name) ? configured.name : defaultTheme;
        configured.palette = generatePalette({ ...getPalette(name), brandColor });
    }
    return configured;
};

const resolveOptions = (options: SheetProps["options"] = {}, context: Record<string, unknown>) =>
    resolveProp(cloneDeep(options), context);

const resolveDataCfg = (dataCfg: SheetProps["dataCfg"], context: Record<string, unknown>) =>
    resolveProp(cloneDeep(dataCfg), context);

const resolveSheetOptions = (
    sheetType: SheetProps["sheetType"],
    dataCfg: SheetProps["dataCfg"],
    options: SheetProps["options"] = {},
    context: Record<string, unknown>
) => {
    const resolvedOptions = resolveOptions(options, context) as Record<string, unknown>;
    if (sheetType === "strategy") {
        return resolveStrategyOptions(resolveDataCfg(dataCfg, context) as never, resolvedOptions as never);
    }
    if (sheetType === "gridAnalysis") {
        return merge({}, resolvedOptions, getGridAnalysisOptions()) as Record<string, unknown>;
    }
    return resolvedOptions;
};

type ResolvedAdaptive = {
    enabled: boolean;
    width: boolean;
    height: boolean;
    getContainer?: () => HTMLElement;
};

const resolveAdaptive = (adaptive: SheetProps["adaptive"], context: Record<string, unknown>): ResolvedAdaptive => {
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
    sheetType: SheetProps["sheetType"],
    dataCfg: SheetProps["dataCfg"],
    options: SheetProps["options"],
    context: Record<string, unknown>,
    container: HTMLElement,
    adaptiveValue: SheetProps["adaptive"]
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

const compactQuery = (query: unknown) => {
    if (!query || typeof query !== "object" || Array.isArray(query)) return undefined;
    const entries = Object.entries(query).filter(([name, value]) => !name.startsWith("$$") && value !== undefined);
    return entries.length ? Object.fromEntries(entries) : undefined;
};

const normalizeCell = (cell: S2CellType | null | undefined): SheetCellData | undefined => {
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
    return Object.fromEntries(
        Object.entries(normalized).filter(([, item]) => item !== undefined)
    ) as unknown as SheetCellData;
};

const normalizeCellEvent = (sheet: SpreadSheet, event: unknown): SheetCellData | undefined => {
    const target = (event as { target?: unknown } | undefined)?.target;
    if (!target) return undefined;
    const cell = sheet.getCell(target as Parameters<SpreadSheet["getCell"]>[0]);
    return normalizeCell(cell);
};

const normalizeOperation = (data: unknown) => ({ value: sanitizeForDash(data), timestamp: Date.now() });

/** Runtime adapter for @antv/s2. */
const Sheet = (props: SheetProps) => {
    const { hashId, token } = antdTheme.useToken();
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
        options: optionsProp,
        events,
        adaptive,
        loading = false,
        sheetType = "pivot",
        themeCfg: themeCfgProp,
        themeColor,
        eventData: _eventData,
        selectionState: _selectionState,
        sortState: _sortState,
        filterState: _filterState,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    const options = optionsProp ?? {};
    const themeCfg = themeCfgProp ?? EMPTY_THEME_CFG;
    void [_eventData, _selectionState, _sortState, _filterState];

    const rootRef = useRef<HTMLDivElement>(null);
    const requestRender = useRef<(() => void) | null>(null);
    const [sheetInstance, setSheetInstance] = useState<SpreadSheet>();
    const dataCfgRef = useRef(dataCfg);
    const optionsRef = useRef(options);
    const adaptiveRef = useRef(adaptive);
    const setPropsRef = useRef(setProps);
    const hasSelection = useRef(Boolean(_selectionState));
    const tokenRef = useRef(token);
    const themeRef = useRef<"dark" | "default">("default");
    const functionContextRef = useRef<Record<string, unknown> | null>(null);
    const {
        reset: resetEvents,
        emit: emitEvent,
        emitLazy: emitLazyEvent,
        getOptions: getEventOptions,
    } = useDashEventPublisher("s2", events, setProps);
    const emitEventRef = useRef(emitEvent);
    const defaultTheme = getTokenThemeName(token);
    tokenRef.current = token;
    themeRef.current = defaultTheme;
    emitEventRef.current = emitEvent;
    if (!functionContextRef.current) {
        functionContextRef.current = {
            ...S2_FUNCTION_CONSTRUCTORS,
            get token() {
                return tokenRef.current;
            },
            get theme() {
                return themeRef.current;
            },
            normalizeCell,
            emit(name: string, detail?: unknown) {
                emitEventRef.current(name, "interaction", sanitizeForDash(detail));
            },
        };
    }
    const functionContext = functionContextRef.current;
    const resolvedThemeCfg = useMemo(
        () =>
            sheetType === "gridAnalysis"
                ? (merge({}, getThemeCfg(token, themeCfg, themeColor), getGridAnalysisThemeCfg(token)) as ThemeCfg)
                : getThemeCfg(token, themeCfg, themeColor),
        [token, themeCfg, themeColor, sheetType]
    );
    const resolvedThemeCfgRef = useRef(resolvedThemeCfg);
    resolvedThemeCfgRef.current = resolvedThemeCfg;
    const instanceSignal = useDeepCompareSignal({ sheetType });
    const themeSignal = useDeepCompareSignal({ hashId, themeCfg: resolvedThemeCfg });
    const dataSignal = useDeepCompareSignal(dataCfg);
    const optionsSignal = useDeepCompareSignal(options);
    const adaptiveSignal = useDeepCompareSignal(adaptive);

    const revisions = useRef({
        data: dataSignal,
        options: optionsSignal,
        theme: themeSignal,
        adaptive: adaptiveSignal,
    });
    revisions.current = { data: dataSignal, options: optionsSignal, theme: themeSignal, adaptive: adaptiveSignal };
    dataCfgRef.current = dataCfg;
    optionsRef.current = options;
    adaptiveRef.current = adaptive;
    setPropsRef.current = setProps;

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

        const Engine = sheetType === "table" ? TableSheet : PivotSheet;
        let instance: SpreadSheet | undefined;
        let disposed = false;
        let pending = false;
        let running = false;
        let fontsChanged = false;
        let applied: typeof revisions.current | undefined;

        const subscribe = (sheet: SpreadSheet) => {
            const onClick = (payload: unknown) => {
                emitLazyEvent("cell:click", "pointer", () => {
                    const cell = normalizeCellEvent(sheet, payload);
                    return cell ? { cell } : undefined;
                });
            };
            const onDoubleClick = (payload: unknown) => {
                emitLazyEvent("cell:doubleClick", "pointer", () => {
                    const cell = normalizeCellEvent(sheet, payload);
                    return cell ? { cell } : undefined;
                });
            };
            const onHover = (payload: unknown) => {
                emitLazyEvent("cell:hover", "pointer", () => {
                    const cell = normalizeCellEvent(sheet, payload);
                    return cell ? { cell } : undefined;
                });
            };
            const onPointerLeave = () => {
                emitEvent("cell:pointerleave", "pointer");
            };
            const onSelection = (cells: S2CellType[]) => {
                const normalizedCells = cells.map(normalizeCell).filter((cell) => cell !== undefined);
                const maxItems = Math.max(
                    0,
                    Math.floor(getEventOptions("selection:change")?.maxItems ?? MAX_SELECTED_CELLS)
                );
                const selectionState = {
                    cells: normalizedCells.slice(0, maxItems),
                    count: normalizedCells.length,
                    truncated: normalizedCells.length > maxItems,
                    timestamp: Date.now(),
                };
                if (selectionState.count || hasSelection.current) {
                    hasSelection.current = selectionState.count > 0;
                    setPropsRef.current?.({ selectionState: hasSelection.current ? selectionState : null });
                }
                emitEvent("selection:change", "selection", selectionState);
            };
            const onReset = () => {
                // S2 also publishes GLOBAL_SELECTED with no cells immediately after reset.
                if (hasSelection.current) setPropsRef.current?.({ selectionState: null });
                hasSelection.current = false;
                emitEvent("selection:reset", "selection", { cells: [], count: 0, truncated: false });
            };
            const onSort = (payload: unknown) => {
                const sortState = normalizeOperation(payload);
                setPropsRef.current?.({ sortState });
                emitEvent("range:sort", "sort", { operation: sortState.value });
            };
            const onFilter = (payload: unknown) => {
                const filterState = normalizeOperation(payload);
                setPropsRef.current?.({
                    filterState,
                });
                emitEvent("range:filter", "filter", { operation: filterState.value });
            };

            sheet.on(S2Event.GLOBAL_CLICK, onClick as never);
            sheet.on(S2Event.GLOBAL_DOUBLE_CLICK, onDoubleClick as never);
            sheet.on(S2Event.GLOBAL_HOVER, onHover as never);
            sheet.on(S2Event.GLOBAL_SELECTED, onSelection as never);
            sheet.on(S2Event.GLOBAL_RESET, onReset);
            sheet.on(S2Event.RANGE_SORT, onSort as never);
            sheet.on(S2Event.RANGE_FILTER, onFilter as never);
            container.addEventListener("pointerleave", onPointerLeave);

            return () => container.removeEventListener("pointerleave", onPointerLeave);
        };
        let unsubscribe: (() => void) | undefined;
        const render = async () => {
            if (!container.clientWidth || !container.clientHeight) return;
            const next = revisions.current;
            const data = dataCfgRef.current;
            const options = optionsRef.current;
            const adaptive = adaptiveRef.current;
            const sizing = resolveAdaptive(adaptive, functionContext);
            const target = getAdaptiveContainer(container, sizing);
            if ((sizing.width && !target.clientWidth) || (sizing.height && !target.clientHeight)) return;

            const reload = !applied || applied.data !== next.data;
            const configure =
                !applied ||
                applied.options !== next.options ||
                applied.adaptive !== next.adaptive ||
                (reload && sheetType === "strategy");
            const restyle = !applied || applied.theme !== next.theme || fontsChanged;
            if (!instance) {
                instance = new Engine(
                    container,
                    resolveDataCfg(data, functionContext) as never,
                    getRuntimeSheetOptions(sheetType, data, options, functionContext, container, adaptive) as never
                );
                unsubscribe = subscribe(instance);
                setSheetInstance(instance);
            } else {
                if (reload) instance.setDataCfg(resolveDataCfg(data, functionContext) as never, true);
                if (configure) {
                    instance.setOptions(
                        getRuntimeSheetOptions(sheetType, data, options, functionContext, container, adaptive) as never,
                        true
                    );
                } else if (sizing.enabled) {
                    const width = sizing.width ? target.clientWidth : instance.options.width;
                    const height = sizing.height ? target.clientHeight : instance.options.height;
                    if (width !== instance.options.width || height !== instance.options.height) {
                        instance.changeSheetSize(width, height);
                    } else if (!reload && !restyle) return;
                } else if (!reload && !restyle) return;
            }
            if (restyle) {
                if (fontsChanged) instance.measureText.cache.clear?.();
                fontsChanged = false;
                instance.setThemeCfg(resolveSheetThemeFonts(resolvedThemeCfgRef.current, container));
            }
            await instance.render(reload || configure || restyle);
            if (!disposed) applied = next;
        };

        // Coalesce bursts while S2 is rendering; never mark newer inputs as applied.
        const schedule = async () => {
            pending = true;
            if (running) return;
            running = true;
            while (pending && !disposed) {
                pending = false;
                try {
                    await render();
                } catch (error) {
                    applied = undefined;
                    if (!disposed) console.error(`S2${id ? ` "${id}"` : ""} failed to render.`, error);
                }
            }
            running = false;
        };
        requestRender.current = schedule;
        const fonts = container.ownerDocument.fonts;
        const onFontsLoaded = () => {
            fontsChanged = true;
            void schedule();
        };
        fonts.addEventListener("loadingdone", onFontsLoaded);
        void schedule();
        return () => {
            disposed = true;
            requestRender.current = null;
            fonts.removeEventListener("loadingdone", onFontsLoaded);
            unsubscribe?.();
            instance?.destroy();
            resetEvents();
            setSheetInstance(undefined);
        };
    }, [emitEvent, emitLazyEvent, resetEvents, functionContext, getEventOptions, id, instanceSignal, sheetType]);

    useResizeObserver(
        () => rootRef.current,
        () => requestRender.current?.(),
        []
    );
    useResizeObserver(
        () => {
            const container = rootRef.current;
            if (!container) return null;
            const sizing = resolveAdaptive(adaptiveRef.current, functionContext);
            const target = getAdaptiveContainer(container, sizing);
            return sizing.enabled && target !== container ? target : null;
        },
        () => requestRender.current?.(),
        [adaptiveSignal, functionContext, instanceSignal]
    );

    useEffect(() => {
        requestRender.current?.();
    }, [adaptiveSignal, dataSignal, optionsSignal, themeSignal]);

    const explicitHeight = style?.height ?? options?.height ?? 450;
    const rootStyle = {
        width: "100%",
        backgroundColor: token.colorBgContainer,
        color: token.colorText,
        ...style,
    } as React.CSSProperties;
    delete rootStyle.height;

    return (
        <SheetContext.Provider value={sheetInstance}>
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
                data-dac-sheet-theme={resolvedThemeCfg.name ?? defaultTheme}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
            >
                {children}
                <Spin spinning={loading} classNames={{ root: "dac-s2-loading" }}>
                    <div ref={rootRef} style={{ width: "100%", height: explicitHeight }} />
                </Spin>
            </div>
        </SheetContext.Provider>
    );
};

export default Sheet;
