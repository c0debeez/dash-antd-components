import { ChartEvent, PLOT_CLASS_NAME, Runtime, extend, stdlib } from "@antv/g2";
import { plotlib as extensionPlotlib } from "@antv/g2-extension-plot";
import { ImageExporter } from "@antv/g";
import { Classic, ClassicDark } from "@antv/g2/esm/theme/index";
import { theme as antdTheme, type GlobalToken } from "antd";
import isEqual from "lodash/isEqual";
import cloneDeep from "lodash/cloneDeep";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { ChartEventDetail, ChartProps } from "props/extensions/Chart";
import { sanitizeForDash } from "utils/antd";
import { downloadDataUrl } from "utils/browserDownload";
import { useDashEventPublisher } from "utils/dashEvents";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { resolveVisualizationFonts } from "utils/visualizationFonts";
import ImageExportButton from "./ImageExportButton";

const AntVChart = extend(Runtime, { ...stdlib(), ...extensionPlotlib() });
const AUTO_MARK_TYPE = "auto";
const DEFAULT_MAX_EVENT_ITEMS = 500;
const RESIZE_DELAY_MS = 75;
const EXPORT_MIME_TYPES = {
    png: "image/png",
    jpeg: "image/jpeg",
    webp: "image/webp",
} as const;
const SELECTION_EVENTS = [
    "element:select",
    "element:unselect",
    "brush:end",
    "brush:remove",
    "brush:filter",
    "brushAxis:highlight",
    "brushAxis:remove",
];

const withFontFamily = (value: unknown, fontFamily: string): unknown => {
    if (!value || typeof value !== "object" || Array.isArray(value)) return value;

    const source = value as Record<string, unknown>;
    const themed = Object.keys(source).reduce<Record<string, unknown>>((result, name) => {
        result[name] = withFontFamily(source[name], fontFamily);
        return result;
    }, {});
    const fontPrefixes = new Set(
        Object.keys(source)
            .map((name) => name.match(/^(.*)Font(?:Size|Weight|Style|Variant)$/)?.[1])
            .filter((prefix): prefix is string => prefix !== undefined)
    );

    fontPrefixes.forEach((prefix) => {
        themed[`${prefix}FontFamily`] = fontFamily;
    });
    if (["fontSize", "fontWeight", "fontStyle", "fontVariant", "fontFamily"].some((name) => name in source)) {
        themed.fontFamily = fontFamily;
    }
    if ("font-family" in source) themed["font-family"] = fontFamily;
    return themed;
};

const getDrillDownTheme = (token: GlobalToken) => ({
    breadCrumb: {
        style: {
            fill: token.colorTextSecondary,
            fontFamily: token.fontFamily,
        },
        active: { fill: token.colorPrimary },
    },
});

const getDefaultTheme = (token: GlobalToken) => {
    const dark = getVisualizationColorScheme(token) === "dark";
    return merge({}, withFontFamily(dark ? ClassicDark() : Classic(), token.fontFamily), {
        type: dark ? "classicDark" : "classic",
        view: {
            viewFill: token.colorBgContainer,
        },
        axis: {
            gridStroke: token.colorBorderSecondary,
            labelFill: token.colorText,
            labelOpacity: 1,
            lineStroke: token.colorBorder,
            tickStroke: token.colorBorder,
            titleFill: token.colorText,
            titleOpacity: 1,
        },
        legendCategory: {
            itemLabelFill: token.colorText,
            itemLabelFillOpacity: 1,
            itemValueFill: token.colorText,
            itemValueFillOpacity: 1,
            navButtonFill: token.colorTextSecondary,
            navPageNumFill: token.colorTextTertiary,
            titleFill: token.colorText,
            titleFillOpacity: 1,
        },
        legendContinuous: {
            connectorStroke: token.colorBorder,
            handleLabelFill: token.colorText,
            handleLabelFillOpacity: 1,
            handleMarkerFill: token.colorBgElevated,
            handleMarkerStroke: token.colorBorder,
            labelFill: token.colorText,
            labelFillOpacity: 1,
            titleFill: token.colorText,
            titleFillOpacity: 1,
        },
        label: {
            connectorStroke: token.colorBorder,
            fill: token.colorText,
            fillOpacity: 1,
        },
        innerLabel: {
            fill: token.colorTextLightSolid,
            fillOpacity: 1,
        },
        htmlLabel: {
            color: token.colorText,
            opacity: 1,
        },
        title: {
            subtitleFill: token.colorTextSecondary,
            titleFill: token.colorText,
        },
        drillDown: getDrillDownTheme(token),
    });
};

const isRecord = (value: unknown): value is Record<string, unknown> =>
    Boolean(value) && typeof value === "object" && !Array.isArray(value);

const sankeyEndpointValue = (value: unknown) => {
    if (!isRecord(value)) return value;
    return value.key ?? value.id ?? value.name ?? value.label;
};

const withSankeyTooltip = (value: Record<string, unknown>): Record<string, unknown> => {
    const spec: Record<string, unknown> = {
        ...value,
        ...(Array.isArray(value.children)
            ? {
                  children: value.children.map((child) => (isRecord(child) ? withSankeyTooltip(child) : child)),
              }
            : {}),
    };
    if (spec.type !== "sankey" || !isRecord(spec.tooltip)) return spec;

    const tooltip = spec.tooltip;
    if (!Array.isArray(tooltip.linkItems)) return spec;
    const linkItems = tooltip.linkItems.map((item) => {
        if (!isRecord(item) || (item.field !== "source" && item.field !== "target")) return item;
        const { field, ...itemOptions } = item;
        return (datum: Record<string, unknown>) => ({
            ...itemOptions,
            value: sankeyEndpointValue(datum[field]),
        });
    });

    return { ...spec, tooltip: { ...tooltip, linkItems } };
};

const withSunburstTheme = (value: Record<string, unknown>, token: GlobalToken): Record<string, unknown> => {
    const spec: Record<string, unknown> = {
        ...value,
        ...(Array.isArray(value.children)
            ? {
                  children: value.children.map((child) => (isRecord(child) ? withSunburstTheme(child, token) : child)),
              }
            : {}),
    };
    if (spec.type !== "sunburst") return spec;

    const style = isRecord(spec.style) ? spec.style : {};
    const state = isRecord(spec.state) ? spec.state : {};
    const activeState = isRecord(state.active) ? state.active : {};
    const inactiveState = isRecord(state.inactive) ? state.inactive : {};
    const interaction = isRecord(spec.interaction) ? spec.interaction : {};
    const drillDown = interaction.drillDown;
    const canThemeDrillDown = spec.interaction !== false && drillDown !== false;

    if (!canThemeDrillDown) {
        return {
            ...spec,
            style: { stroke: token.colorBgContainer, ...style },
            state: {
                ...state,
                active: { stroke: token.colorText, ...activeState },
                inactive: { stroke: token.colorBgContainer, ...inactiveState },
            },
        };
    }

    const drillDownConfig = isRecord(drillDown) ? drillDown : {};
    const breadCrumb = isRecord(drillDownConfig.breadCrumb) ? drillDownConfig.breadCrumb : {};
    const breadCrumbStyle = isRecord(breadCrumb.style) ? breadCrumb.style : {};
    const breadCrumbActive = isRecord(breadCrumb.active) ? breadCrumb.active : {};

    return {
        ...spec,
        style: { stroke: token.colorBgContainer, ...style },
        state: {
            ...state,
            active: { stroke: token.colorText, ...activeState },
            inactive: { stroke: token.colorBgContainer, ...inactiveState },
        },
        interaction: {
            ...interaction,
            drillDown: {
                ...drillDownConfig,
                breadCrumb: {
                    ...breadCrumb,
                    style: { ...getDrillDownTheme(token).breadCrumb.style, ...breadCrumbStyle },
                    active: { fill: token.colorPrimary, ...breadCrumbActive },
                },
            },
        },
    };
};

const finiteCoordinate = (...values: unknown[]) =>
    values.find((value) => typeof value === "number" && Number.isFinite(value)) as number | undefined;

const normalizeEventDetail = (event: unknown): ChartEventDetail => {
    const source = event && typeof event === "object" ? (event as Record<string, any>) : {}; // eslint-disable-line @typescript-eslint/no-explicit-any
    const eventData = source.data && typeof source.data === "object" ? source.data : undefined;
    const client = source.client && typeof source.client === "object" ? source.client : undefined;
    const pointX = finiteCoordinate(client?.x, source.offsetX, source.x);
    const pointY = finiteCoordinate(client?.y, source.offsetY, source.y);
    const datum = sanitizeForDash(eventData && "data" in eventData ? eventData.data : eventData);
    const selection = sanitizeForDash(eventData?.selection);
    const data = Array.isArray(datum) ? datum : undefined;

    return {
        ...(datum === undefined || Array.isArray(datum) ? {} : { datum }),
        ...(data === undefined ? {} : { data }),
        ...(selection === undefined ? {} : { selection }),
        ...(pointX === undefined || pointY === undefined ? {} : { pointer: { x: pointX, y: pointY } }),
    };
};

const eventDataItems = (detail: ChartEventDetail) => detail.data ?? (detail.datum === undefined ? [] : [detail.datum]);

const withoutData = (spec: Record<string, unknown>) => {
    const { data: _data, ...rest } = spec;
    void _data;
    return rest;
};

const hasNestedData = (spec: Record<string, unknown>): boolean => {
    if (!Array.isArray(spec.children)) return false;
    return spec.children.some(
        (child: unknown) =>
            child != null &&
            typeof child === "object" &&
            (Object.prototype.hasOwnProperty.call(child, "data") || hasNestedData(child as Record<string, unknown>))
    );
};

const canChangeData = (previous: Record<string, unknown> | null, next: Record<string, unknown>) =>
    previous != null &&
    previous.type !== AUTO_MARK_TYPE &&
    next.type !== AUTO_MARK_TYPE &&
    Object.prototype.hasOwnProperty.call(previous, "data") &&
    Object.prototype.hasOwnProperty.call(next, "data") &&
    !hasNestedData(previous) &&
    !hasNestedData(next) &&
    !isEqual(previous.data, next.data) &&
    isEqual(withoutData(previous), withoutData(next));

const scaleCanvas = (source: HTMLCanvasElement, pixelRatio: number) => {
    if (pixelRatio === 1) return source;
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(source.width * pixelRatio));
    canvas.height = Math.max(1, Math.round(source.height * pixelRatio));
    const context = canvas.getContext("2d");
    if (!context) return source;
    context.drawImage(source, 0, 0, canvas.width, canvas.height);
    return canvas;
};

const resolveExtensionSpec = async (spec: Record<string, unknown>) => {
    if (spec.type !== AUTO_MARK_TYPE) return spec;
    const { Auto } = await import(/* webpackChunkName: "async-chart-ava" */ "@antv/g2-extension-ava");
    return { ...spec, type: Auto };
};

const constantEncodeValue = (value: unknown, data: unknown) => {
    if (value != null && typeof value === "object") {
        const channel = value as Record<string, unknown>;
        return channel.type === "constant" ? channel.value : undefined;
    }
    if (
        typeof value === "string" &&
        Array.isArray(data) &&
        data.some((datum) => datum != null && typeof datum === "object" && value in datum)
    ) {
        return undefined;
    }
    return value;
};

const withDataUpdateAnimation = (spec: Record<string, unknown>) => {
    const encode = spec.encode;
    if (encode == null || typeof encode !== "object") return spec;

    const channels = encode as Record<string, unknown>;
    const duration = constantEncodeValue(channels.updateDuration, spec.data);
    const easing = constantEncodeValue(channels.updateEasing, spec.data);
    if (typeof duration !== "number" && typeof easing !== "string") return spec;

    const animate = spec.animate;
    const animations = animate != null && typeof animate === "object" ? (animate as Record<string, unknown>) : {};
    const update = animations.update;
    const updateAnimation = update != null && typeof update === "object" ? (update as Record<string, unknown>) : {};
    const normalizedSpec =
        animate === false || update === false
            ? spec
            : {
                  ...spec,
                  animate: {
                      ...animations,
                      update: {
                          ...(typeof duration === "number" ? { duration } : {}),
                          ...(typeof easing === "string" ? { easing } : {}),
                          ...updateAnimation,
                      },
                  },
              };

    const axis = normalizedSpec.axis;
    if (axis === false) return normalizedSpec;
    const axes = axis != null && typeof axis === "object" ? (axis as Record<string, unknown>) : {};
    const xAxis = axes.x;
    if (xAxis === false) return normalizedSpec;
    const xAxisOptions = xAxis != null && typeof xAxis === "object" ? (xAxis as Record<string, unknown>) : {};
    if (xAxisOptions.animate !== undefined) return normalizedSpec;

    return {
        ...normalizedSpec,
        axis: {
            ...axes,
            x: {
                ...xAxisOptions,
                animate: {
                    ...(typeof duration === "number" ? { duration } : {}),
                    ...(typeof easing === "string" ? { easing } : {}),
                },
            },
        },
    };
};

const resolveResponsive = (responsive: ChartProps["responsive"], options: Record<string, unknown>) => {
    if (responsive === true || responsive === false) return responsive;
    const explicit = options.autoFit;
    if (typeof explicit === "boolean") return explicit;
    return !(typeof options.width === "number" && typeof options.height === "number");
};

type ChartSize = { width: number; height: number };

const measureChart = (container: HTMLDivElement | null, spec: Record<string, unknown>): ChartSize | null => {
    if (!container || container.clientWidth <= 0 || container.clientHeight <= 0) return null;
    const fixedSize = (value: unknown, fallback: number) =>
        typeof value === "number" && Number.isFinite(value) && value > 0 ? value : fallback;
    return {
        width: fixedSize(spec.width, container.clientWidth),
        height: fixedSize(spec.height, container.clientHeight),
    };
};

const sameSize = (a: ChartSize | null, b: ChartSize | null) =>
    a === b || (a !== null && b !== null && a.width === b.width && a.height === b.height);

const withImageExportMargin = (spec: Record<string, unknown>, enabled: boolean) => {
    if (!enabled) return spec;
    const margin = typeof spec.margin === "number" ? spec.margin : 0;
    const marginRight = typeof spec.marginRight === "number" ? spec.marginRight : margin;
    return { ...spec, marginRight: Math.max(marginRight, 30) };
};

/** G2 runtime adapter. */
const Chart = (props: ChartProps) => {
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
        options = {},
        events,
        responsive = "auto",
        eventData: _eventData,
        selectionState: _selectionState,
        viewState: _viewState,
        export: imageExport,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    void [_eventData, _selectionState, _viewState];

    const defaultTheme = useMemo(() => getDefaultTheme(token), [token]);
    const rootRef = useRef<HTMLDivElement>(null);
    const chartRef = useRef<InstanceType<typeof AntVChart> | null>(null);
    const optionsRef = useRef(options);
    const defaultThemeRef = useRef(defaultTheme);
    const propsRef = useRef(props);
    const setPropsRef = useRef(setProps);
    const responsiveRef = useRef(responsive);
    const imageExportRef = useRef(imageExport);
    const requestedOptionsRef = useRef(options);
    const appliedSpecRef = useRef<Record<string, unknown> | null>(null);
    const renderedSizeRef = useRef<ChartSize | null>(null);
    const pendingRenderRef = useRef(false);
    const resizeTimerRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    const generationRef = useRef(0);
    const renderRequestRef = useRef(0);
    const renderQueueRef = useRef<Promise<void>>(Promise.resolve());
    const [exporting, setExporting] = useState(false);
    const functionContextRef = useRef<Record<string, unknown>>({ component: "Chart", id, props, chart: null });
    const selectedElementsRef = useRef(new Map<string, unknown>());
    const {
        emit: emitEvent,
        emitLazy: emitLazyEvent,
        getOptions: getEventOptions,
    } = useDashEventPublisher("g2", events, setProps);
    const optionsSignal = useDeepCompareSignal(options);
    const themeSignal = useDeepCompareSignal(defaultTheme);
    const configSignal = useDeepCompareSignal({ responsive, imageExport: Boolean(imageExport) });
    const hasResizeObserver = typeof ResizeObserver !== "undefined";

    optionsRef.current = options;
    defaultThemeRef.current = defaultTheme;
    propsRef.current = props;
    setPropsRef.current = setProps;
    responsiveRef.current = responsive;
    imageExportRef.current = imageExport;
    functionContextRef.current.id = id;
    functionContextRef.current.props = propsRef.current;

    const forwardedAttributes = useMemo(
        () =>
            Object.fromEntries(
                Object.entries(otherProps).filter(
                    ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
                )
            ),
        [otherProps]
    );

    const getResolvedSpec = (chart: InstanceType<typeof AntVChart>) => {
        // Engines may mutate their options; keep their working copy outside Dash state.
        const resolvedOptions = resolveProp(cloneDeep(optionsRef.current), functionContextRef.current) as Record<
            string,
            unknown
        >;
        const autoFit = resolveResponsive(responsiveRef.current, resolvedOptions);
        let spec: Record<string, unknown> = { ...resolvedOptions, autoFit };
        if (spec.theme === undefined) {
            spec.theme = defaultThemeRef.current;
        } else if (spec.theme && typeof spec.theme === "object" && !Array.isArray(spec.theme)) {
            spec.theme = merge({}, defaultThemeRef.current, spec.theme);
        }
        if (responsiveRef.current === true) {
            delete spec.width;
            delete spec.height;
        }
        spec = withImageExportMargin(spec, Boolean(imageExportRef.current));
        spec = withSankeyTooltip(spec);
        spec = withSunburstTheme(spec, token);
        spec = withDataUpdateAnimation(spec);
        if (rootRef.current) {
            spec.theme = resolveVisualizationFonts(spec.theme, rootRef.current);
            if (isRecord(spec.interaction)) {
                spec.interaction = resolveVisualizationFonts(spec.interaction, rootRef.current);
            }
        }
        functionContextRef.current.chart = chart;
        return spec;
    };

    const renderChart = (chart: InstanceType<typeof AntVChart>, spec: Record<string, unknown>, generation: number) => {
        const request = ++renderRequestRef.current;
        requestedOptionsRef.current = optionsRef.current;
        pendingRenderRef.current = false;
        const managesSize = hasResizeObserver && spec.autoFit === true;
        const isCurrent = () =>
            generation === generationRef.current && request === renderRequestRef.current && chart === chartRef.current;
        const update = async () => {
            try {
                if (!isCurrent()) return;
                if (managesSize && !measureChart(rootRef.current, spec)) {
                    pendingRenderRef.current = true;
                    return;
                }
                const runtimeSpec = await resolveExtensionSpec(spec);
                if (!isCurrent()) return;
                // Extension loading can finish after the container has been hidden again.
                const size = managesSize ? measureChart(rootRef.current, spec) : null;
                if (managesSize && !size) {
                    pendingRenderRef.current = true;
                    return;
                }
                if (sameSize(renderedSizeRef.current, size) && canChangeData(appliedSpecRef.current, spec)) {
                    await chart.changeData(runtimeSpec.data);
                } else {
                    // G2 merges specs, including coordinates and mark transforms. Dash options replace them.
                    // Keep listeners, but also remove layout attributes that clear() intentionally retains.
                    chart.clear(false);
                    Object.keys(chart.options()).forEach((key) => chart.attr(key, undefined));
                    // The wrapper owns sizing when observing the container. Disable G2's separate
                    // window resize handler so it cannot race the render queue or fit hidden charts.
                    chart.options({ type: "view", ...runtimeSpec, ...(size && { ...size, autoFit: false }) } as never);
                    await chart.render();
                }
                if (generation === generationRef.current && chart === chartRef.current) {
                    appliedSpecRef.current = spec;
                    renderedSizeRef.current = size;
                }
            } catch (error) {
                if (generation === generationRef.current && chart === chartRef.current) {
                    appliedSpecRef.current = null;
                    renderedSizeRef.current = null;
                    if (request === renderRequestRef.current) {
                        console.error(`G2${id ? ` "${id}"` : ""} failed to render.`, error);
                    }
                }
            }
        };
        renderQueueRef.current = renderQueueRef.current.then(update);
        return renderQueueRef.current;
    };

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const generation = ++generationRef.current;
        renderQueueRef.current = Promise.resolve();
        appliedSpecRef.current = null;
        renderedSizeRef.current = null;
        const autoFit = resolveResponsive(
            responsiveRef.current,
            optionsRef.current as unknown as Record<string, unknown>
        );
        const chart = new AntVChart({ container, autoFit: autoFit && !hasResizeObserver });
        const functionContext = functionContextRef.current;
        chartRef.current = chart;
        functionContext.chart = chart;

        chart.on("element:click", (event) => {
            emitLazyEvent("element:click", "pointer", () => normalizeEventDetail(event));
        });
        chart.on("plot:click", (event) => {
            const source = event && typeof event === "object" ? (event as Record<string, any>) : {}; // eslint-disable-line @typescript-eslint/no-explicit-any
            if (source.target?.className === PLOT_CLASS_NAME) {
                emitLazyEvent("plot:click", "pointer", () => normalizeEventDetail(event));
            }
        });
        chart.on("element:pointerover", (event) => {
            emitLazyEvent("element:pointerover", "pointer", () => normalizeEventDetail(event));
        });
        chart.on("element:pointerout", (event) => {
            emitLazyEvent("element:pointerout", "pointer", () => normalizeEventDetail(event));
        });
        SELECTION_EVENTS.forEach((eventName) => {
            chart.on(eventName, (event) => {
                const detail = normalizeEventDetail(event);
                const isRemove = eventName.endsWith(":remove");
                const isElement = eventName.startsWith("element:");
                const mode = isElement ? "element" : eventName.startsWith("brushAxis:") ? "axis" : "brush";

                if (isElement && detail.datum !== undefined) {
                    const key = JSON.stringify(detail.datum);
                    if (eventName === "element:unselect") selectedElementsRef.current.delete(key);
                    else selectedElementsRef.current.set(key, detail.datum);
                } else if (isRemove) {
                    selectedElementsRef.current.clear();
                }

                const records = isElement ? [...selectedElementsRef.current.values()] : eventDataItems(detail);
                const maxItems = Math.max(
                    0,
                    Math.floor(getEventOptions(eventName)?.maxItems ?? DEFAULT_MAX_EVENT_ITEMS)
                );
                const selectionState = isRemove
                    ? null
                    : {
                          mode,
                          data: records.slice(0, maxItems),
                          count: records.length,
                          truncated: records.length > maxItems,
                          ...(detail.selection === undefined ? {} : { selection: detail.selection }),
                          timestamp: Date.now(),
                      };
                setPropsRef.current?.({ selectionState });
                emitEvent(eventName, "selection", {
                    ...detail,
                    data: records.slice(0, maxItems),
                    count: records.length,
                    truncated: records.length > maxItems,
                });
            });
        });
        chart.on(ChartEvent.AFTER_CHANGE_SIZE, () => {
            const bounds = container.getBoundingClientRect();
            const viewState = {
                width: bounds.width,
                height: bounds.height,
                autoFit: appliedSpecRef.current?.autoFit === true,
                timestamp: Date.now(),
            };
            setPropsRef.current?.({ viewState });
            emitEvent("afterchangesize", "viewport", viewState);
        });

        void renderChart(chart, getResolvedSpec(chart), generation);

        return () => {
            generationRef.current += 1;
            clearTimeout(resizeTimerRef.current);
            chart.off();
            chart.destroy();
            if (chartRef.current === chart) chartRef.current = null;
            if (functionContext.chart === chart) functionContext.chart = null;
        };
        // Theme changes recreate the runtime so extension interactions do not retain stale token values.
        // configSignal and themeSignal intentionally represent deep comparisons.
    }, [configSignal, emitEvent, emitLazyEvent, getEventOptions, themeSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        if (!chart || isEqual(requestedOptionsRef.current, optionsRef.current)) return;
        const spec = getResolvedSpec(chart);
        selectedElementsRef.current.clear();
        setPropsRef.current?.({ selectionState: null });
        void renderChart(chart, spec, generationRef.current);
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useResizeObserver(
        () => rootRef.current,
        (entry) => {
            clearTimeout(resizeTimerRef.current);
            if (entry.contentRect.width <= 0 || entry.contentRect.height <= 0) return;
            resizeTimerRef.current = setTimeout(() => {
                const chart = chartRef.current;
                if (!chart) return;
                const generation = generationRef.current;
                if (pendingRenderRef.current) {
                    void renderChart(chart, getResolvedSpec(chart), generation);
                    return;
                }

                const request = renderRequestRef.current;
                renderQueueRef.current = renderQueueRef.current.then(async () => {
                    const isCurrentChart = () => generation === generationRef.current && chart === chartRef.current;
                    if (!isCurrentChart() || request !== renderRequestRef.current) return;
                    const spec = appliedSpecRef.current;
                    if (spec?.autoFit !== true) return;
                    const size = measureChart(rootRef.current, spec);
                    if (!size || sameSize(renderedSizeRef.current, size)) return;
                    try {
                        await chart.changeSize(size.width, size.height);
                        if (isCurrentChart()) renderedSizeRef.current = size;
                    } catch (error) {
                        if (isCurrentChart()) console.error(`G2${id ? ` "${id}"` : ""} failed to resize.`, error);
                    }
                });
            }, RESIZE_DELAY_MS);
        },
        [configSignal, themeSignal],
        resolveResponsive(responsive, options)
    );

    const exportImage = () => {
        const chart = chartRef.current;
        if (!chart || !imageExport || exporting) return;
        const config = imageExport === true ? {} : imageExport;
        const { format = "png", filename = "chart", quality = 0.92, pixelRatio = 1 } = config;
        const normalizedQuality = Math.min(1, Math.max(0, quality));
        const normalizedPixelRatio = Math.max(0.1, pixelRatio);
        setExporting(true);

        void (async () => {
            const contextCanvas = chart.getContext().canvas;
            if (!contextCanvas) throw new Error("G2 canvas is unavailable for image export.");

            const exporter = new ImageExporter({ canvas: contextCanvas });
            const exportCanvas = scaleCanvas(await exporter.toCanvas(), normalizedPixelRatio);
            const dataUrl = exportCanvas.toDataURL(EXPORT_MIME_TYPES[format], normalizedQuality);
            downloadDataUrl(dataUrl, `${filename}.${format}`);
        })()
            .catch((error: unknown) => {
                console.error(`G2${id ? ` "${id}"` : ""} failed to export image.`, error);
            })
            .finally(() => {
                setExporting(false);
            });
    };

    const explicitHeight = style?.height ?? options.height ?? 450;
    const rootStyle = { width: "100%", height: explicitHeight, ...style } as React.CSSProperties;

    return (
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <div style={{ position: "relative", isolation: "isolate", width: "100%", height: "100%" }}>
                <div ref={rootRef} style={{ width: "100%", height: "100%" }} />
                {imageExport ? (
                    <ImageExportButton
                        label={imageExport === true ? undefined : imageExport.label}
                        loading={exporting}
                        onClick={exportImage}
                    />
                ) : null}
            </div>
        </div>
    );
};

export default Chart;
