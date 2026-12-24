import { ChartEvent, PLOT_CLASS_NAME, Runtime, extend, stdlib } from "@antv/g2";
import { plotlib as extensionPlotlib } from "@antv/g2-extension-plot";
import { Classic, ClassicDark } from "@antv/g2/esm/theme/index";
import antdTheme, { type GlobalToken } from "antd/es/theme";
import isEqual from "lodash/isEqual";
import cloneDeep from "lodash/cloneDeep";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef } from "react";
import type { ChartEventDetail, ChartImageExportConfig, ChartProps } from "props/extensions/Chart";
import { sanitizeForDash } from "utils/antd";
import { downloadDataUrl } from "utils/browserDownload";
import { useDashEventPublisher } from "utils/dashEvents";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { resolveVisualizationFonts } from "utils/visualizationFonts";
import { useImageExport } from "./useImageExport";
import ImageExportButton from "./ImageExportButton";
import { rasterizeChart } from "./chartImageExport";
import { observeChartTooltip, usesNativeTooltipBounds } from "./chartTooltip";
import { getChartTheme } from "./chartTheme";
import "./Chart.css";

const AntVChart = extend(Runtime, { ...stdlib(), ...extensionPlotlib() });
const AUTO_MARK_TYPE = "auto";
const DEFAULT_MAX_EVENT_ITEMS = 500;
const RESIZE_DELAY_MS = 75;
const ZERO_HEIGHT_WARNING_DELAY_MS = 500;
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

const resolveChartData = (data: unknown, context: Record<string, unknown>): unknown => {
    if (Array.isArray(data)) return data;
    if (isRecord(data) && Array.isArray(data.value)) {
        const { value, ...rest } = data;
        return { ...(resolveProp(rest, context) as Record<string, unknown>), value };
    }
    return resolveProp(data, context);
};

const resolveChartSpec = (spec: Record<string, unknown>, context: Record<string, unknown>): Record<string, unknown> => {
    const hasData = Object.prototype.hasOwnProperty.call(spec, "data");
    const hasChildren = Array.isArray(spec.children);
    if (!hasData && !hasChildren) {
        return resolveProp(spec, context) as Record<string, unknown>;
    }
    const { data, children, ...rest } = spec;
    const resolved = resolveProp(rest, context) as Record<string, unknown>;
    if (hasData) resolved.data = resolveChartData(data, context);
    if (Array.isArray(children)) {
        resolved.children = children.map((child: unknown) =>
            isRecord(child) ? resolveChartSpec(child, context) : resolveProp(child, context)
        );
    }
    return resolved;
};

const sankeyEndpointValue = (value: unknown) => {
    if (!isRecord(value)) return value;
    return value.key ?? value.id ?? value.name ?? value.label;
};

const withSankeyTooltip = (spec: Record<string, unknown>): Record<string, unknown> => {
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

const withMarkDefaults = (spec: Record<string, unknown>, token: GlobalToken): Record<string, unknown> => {
    // The resolved spec is already a private copy. Only replace branches that need mark defaults.
    if (Array.isArray(spec.children)) {
        spec.children = spec.children.map((child) => (isRecord(child) ? withMarkDefaults(child, token) : child));
    }
    if (spec.type === "sankey") return withSankeyTooltip(spec);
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

const dashPropChecksEnabled = () => {
    try {
        return JSON.parse(document.getElementById("_dash-config")?.textContent ?? "{}").props_check === true;
    } catch {
        return false;
    }
};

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
        options: optionsProp,
        events,
        responsive = "auto",
        tooltipBoundary = false,
        tooltipPadding = 8,
        eventData: _eventData,
        selectionState: _selectionState,
        viewState: _viewState,
        export: imageExport,
        exportRequest,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    const options = optionsProp ?? {};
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
    const appliedLayoutRef = useRef(-1);
    const appliedOptionsRef = useRef<Record<string, unknown> | null>(null);
    const appliedSpecRef = useRef<Record<string, unknown> | null>(null);
    const renderedSizeRef = useRef<ChartSize | null>(null);
    const failedSizeRef = useRef<ChartSize | null>(null);
    const pendingRenderRef = useRef(false);
    const resizeTimerRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    const heightWarningRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    const warnedHeightRef = useRef(false);
    const generationRef = useRef(0);
    const renderRequestRef = useRef(0);
    const renderQueueRef = useRef<Promise<void>>(Promise.resolve());
    const functionContextRef = useRef<Record<string, unknown>>({ component: "Chart", id, props, chart: null });
    const selectedElementsRef = useRef(new Map<unknown, unknown>());
    const lastSelectionPropRef = useRef(_selectionState);
    const hasSelectionRef = useRef(_selectionState != null);
    const lastViewStateRef = useRef<(ChartSize & { autoFit: boolean }) | null>(null);
    const {
        reset: resetEvents,
        emit: emitEvent,
        emitLazy: emitLazyEvent,
        getOptions: getEventOptions,
    } = useDashEventPublisher(
        "g2",
        events,
        setProps &&
            ((update) => {
                const eventData = update.eventData;
                if (isRecord(eventData) && eventData.name === "afterchangesize") {
                    setProps?.({ ...update, viewState: eventData.detail });
                } else {
                    setProps?.(update);
                }
            })
    );
    const optionsSignal = useDeepCompareSignal(options);
    const themeSignal = useDeepCompareSignal(defaultTheme);
    const layoutSignal = useDeepCompareSignal({ responsive, imageExport: Boolean(imageExport) });
    const hasResizeObserver = typeof ResizeObserver !== "undefined";

    optionsRef.current = options;
    defaultThemeRef.current = defaultTheme;
    propsRef.current = props;
    setPropsRef.current = setProps;
    responsiveRef.current = responsive;
    imageExportRef.current = imageExport;
    functionContextRef.current.id = id;
    functionContextRef.current.props = propsRef.current;
    if (lastSelectionPropRef.current !== _selectionState) {
        lastSelectionPropRef.current = _selectionState;
        hasSelectionRef.current = _selectionState != null;
    }

    const forwardedAttributes = useMemo(
        () =>
            Object.fromEntries(
                Object.entries(otherProps).filter(
                    ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
                )
            ),
        [otherProps]
    );

    const getResolvedSpec = (chart: InstanceType<typeof AntVChart>, rawOptions: Record<string, unknown>) => {
        // Engines may mutate their options; keep their working copy outside Dash state.
        const resolvedOptions = resolveChartSpec(cloneDeep(rawOptions), functionContextRef.current);
        const autoFit = resolveResponsive(responsiveRef.current, resolvedOptions);
        let spec: Record<string, unknown> = { ...resolvedOptions, autoFit };
        if (typeof spec.theme === "string") {
            spec.theme = getChartTheme(spec.theme, defaultThemeRef.current.type === "classicDark");
        }
        if (spec.theme === undefined) {
            spec.theme = defaultThemeRef.current;
        } else if (isRecord(spec.theme)) {
            // An explicit G2 theme must not inherit the opposite color scheme.
            const base = defaultThemeRef.current;
            const { dark: darkOverrides, ...theme } = spec.theme;
            const type = theme.type;
            const override = type !== base.type && (type === "classic" || type === "classicDark");
            const isDark = (type ?? base.type) === "classicDark";
            spec.theme = merge(
                {},
                override ? withFontFamily(type === "classicDark" ? ClassicDark() : Classic(), token.fontFamily) : base,
                theme,
                isDark && isRecord(darkOverrides) ? darkOverrides : {}
            );
        }
        if (responsiveRef.current === true) {
            delete spec.width;
            delete spec.height;
        }
        spec = withImageExportMargin(spec, Boolean(imageExportRef.current));
        spec = withMarkDefaults(spec, token);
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

    const clearSelection = () => {
        selectedElementsRef.current.clear();
        if (!hasSelectionRef.current) return;
        hasSelectionRef.current = false;
        setPropsRef.current?.({ selectionState: null });
    };

    const checkContainerHeight = () => {
        const container = rootRef.current;
        if (
            !container ||
            container.clientWidth <= 0 ||
            container.clientHeight > 0 ||
            warnedHeightRef.current ||
            heightWarningRef.current !== undefined ||
            !dashPropChecksEnabled()
        )
            return;
        heightWarningRef.current = setTimeout(() => {
            heightWarningRef.current = undefined;
            if (
                container === rootRef.current &&
                container.clientWidth > 0 &&
                container.clientHeight === 0 &&
                getComputedStyle(container).visibility === "visible"
            ) {
                warnedHeightRef.current = true;
                console.warn(
                    `G2${id ? ` "${id}"` : ""} has no container height. Set a CSS height or give its parent a definite height.`
                );
            }
        }, ZERO_HEIGHT_WARNING_DELAY_MS);
    };

    const renderChart = (chart: InstanceType<typeof AntVChart>, generation: number) => {
        const request = ++renderRequestRef.current;
        const rawOptions = optionsRef.current;

        pendingRenderRef.current = false;
        failedSizeRef.current = null;
        const isCurrent = () =>
            generation === generationRef.current && request === renderRequestRef.current && chart === chartRef.current;
        const update = async () => {
            let size: ChartSize | null = null;
            try {
                if (!isCurrent()) return;
                // Reuse the applied layout when only root data changed. G2 can mutate
                // its inputs, so resolve a private copy even on the incremental path.
                const previousSpec = appliedSpecRef.current;
                if (
                    previousSpec &&
                    appliedLayoutRef.current === layoutSignal &&
                    canChangeData(appliedOptionsRef.current, rawOptions)
                ) {
                    const observe = hasResizeObserver && previousSpec.autoFit === true;
                    size = observe ? measureChart(rootRef.current, previousSpec) : null;
                    if (observe && !size) {
                        pendingRenderRef.current = true;
                        checkContainerHeight();
                        return;
                    }
                    if (sameSize(renderedSizeRef.current, size)) {
                        const data = resolveChartData(cloneDeep(rawOptions.data), functionContextRef.current);
                        await chart.changeData(data);
                        if (generation === generationRef.current && chart === chartRef.current) {
                            appliedOptionsRef.current = rawOptions;
                            appliedSpecRef.current = { ...previousSpec, data };
                        }
                        return;
                    }
                }
                const spec = getResolvedSpec(chart, rawOptions);
                const managesSize = hasResizeObserver && spec.autoFit === true;
                size = managesSize ? measureChart(rootRef.current, spec) : null;
                if (managesSize && !size) {
                    pendingRenderRef.current = true;
                    checkContainerHeight();
                    return;
                }
                if (previousSpec && isEqual(appliedOptionsRef.current, rawOptions)) {
                    // A layout change alone must not clear the scene or the user's selection.
                    chart
                        .attr("marginRight", spec.marginRight)
                        .attr("autoFit", size ? false : spec.autoFit)
                        .attr("width", size?.width ?? spec.width)
                        .attr("height", size?.height ?? spec.height);
                } else {
                    const runtimeSpec = await resolveExtensionSpec(spec);
                    if (!isCurrent()) return;
                    // Extension loading can finish after the container has been hidden again.
                    size = managesSize ? measureChart(rootRef.current, spec) : null;
                    if (managesSize && !size) {
                        pendingRenderRef.current = true;
                        return;
                    }
                    // G2 merges specs, including coordinates and mark transforms. Dash options replace them.
                    // Keep listeners, but also remove layout attributes that clear() intentionally retains.
                    chart.clear(false);
                    Object.keys(chart.options()).forEach((key) => chart.attr(key, undefined));
                    // The wrapper owns sizing when observing the container. Disable G2's separate
                    // window resize handler so it cannot race the render queue or fit hidden charts.
                    chart.options({ type: "view", ...runtimeSpec, ...(size && { ...size, autoFit: false }) } as never);
                }
                await chart.render();
                if (generation === generationRef.current && chart === chartRef.current) {
                    appliedOptionsRef.current = rawOptions;
                    appliedLayoutRef.current = layoutSignal;
                    appliedSpecRef.current = spec;
                    renderedSizeRef.current = size;
                }
            } catch (error) {
                if (generation === generationRef.current && chart === chartRef.current) {
                    appliedOptionsRef.current = null;
                    appliedSpecRef.current = null;
                    renderedSizeRef.current = null;
                    if (request === renderRequestRef.current) {
                        failedSizeRef.current = size;
                        console.error(`G2${id ? ` "${id}"` : ""} failed to render.`, error);
                    }
                }
            }
        };
        renderQueueRef.current = renderQueueRef.current.then(update);
        return renderQueueRef.current;
    };

    const resizeChart = async (chart: InstanceType<typeof AntVChart>, size: ChartSize, generation: number) => {
        const isCurrent = () => generation === generationRef.current && chart === chartRef.current;
        const request = renderRequestRef.current;
        try {
            // G2 changeSize attaches an uncaught continuation if render rejects.
            chart.emit(ChartEvent.BEFORE_CHANGE_SIZE);
            chart.attr("width", size.width).attr("height", size.height);
            await chart.render();
            if (isCurrent()) {
                renderedSizeRef.current = size;
                chart.emit(ChartEvent.AFTER_CHANGE_SIZE);
            }
        } catch (error) {
            if (isCurrent() && request === renderRequestRef.current) {
                appliedOptionsRef.current = null;
                appliedSpecRef.current = null;
                failedSizeRef.current = size;
                console.error(`G2${id ? ` "${id}"` : ""} failed to resize.`, error);
            }
        }
    };

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const generation = ++generationRef.current;
        renderQueueRef.current = Promise.resolve();
        appliedOptionsRef.current = null;
        appliedSpecRef.current = null;
        renderedSizeRef.current = null;
        lastViewStateRef.current = null;
        warnedHeightRef.current = false;
        if (generation > 1) clearSelection();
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

                let records = eventDataItems(detail);
                if (isElement) {
                    const elements = selectedElementsRef.current;
                    if (detail.data) {
                        // Built-in G2 selection events carry the complete selection, including equal rows.
                        elements.clear();
                        const interaction = appliedSpecRef.current?.interaction;
                        const elementSelect = isRecord(interaction) ? interaction.elementSelect : undefined;
                        if (
                            isRecord(elementSelect) &&
                            elementSelect.single === true &&
                            !elementSelect.multipleSelectHotkey
                        ) {
                            // In single mode G2 prepends the clicked datum to the selected group's data.
                            records = records.slice(1);
                        }
                    } else {
                        const rawEvent = isRecord(event) ? event : {};
                        const payload = isRecord(rawEvent.data) ? rawEvent.data : {};
                        const key = rawEvent.target ?? payload.data ?? rawEvent.data;
                        if (eventName === "element:unselect") {
                            if (detail.datum === undefined || key === undefined) elements.clear();
                            else elements.delete(key);
                        } else if (detail.datum !== undefined && key !== undefined) {
                            elements.set(key, detail.datum);
                        }
                        records = [...elements.values()];
                    }
                }

                const maxItems = Math.max(
                    0,
                    Math.floor(getEventOptions(eventName)?.maxItems ?? DEFAULT_MAX_EVENT_ITEMS)
                );
                const data = records.slice(0, maxItems);
                const count = records.length;
                const truncated = count > maxItems;
                if (isRemove || (isElement && count === 0)) {
                    clearSelection();
                } else {
                    hasSelectionRef.current = true;
                    setPropsRef.current?.({
                        selectionState: {
                            mode,
                            data,
                            count,
                            truncated,
                            ...(detail.selection === undefined ? {} : { selection: detail.selection }),
                            timestamp: Date.now(),
                        },
                    });
                }
                emitEvent(eventName, "selection", {
                    ...detail,
                    data,
                    count,
                    truncated,
                });
            });
        });
        chart.on(ChartEvent.AFTER_CHANGE_SIZE, () => {
            emitLazyEvent("afterchangesize", "viewport", () => {
                if (generation !== generationRef.current) return undefined;
                const bounds = chart.getContext().canvas?.getConfig();
                if (!bounds?.width || !bounds.height) return undefined;
                const { width, height } = bounds;
                const autoFit = appliedSpecRef.current?.autoFit === true;
                const previous = lastViewStateRef.current;
                if (previous && previous.autoFit === autoFit && sameSize(previous, { width, height })) return undefined;
                lastViewStateRef.current = { width, height, autoFit };
                return { width, height, autoFit, timestamp: Date.now() };
            });
        });

        return () => {
            generationRef.current += 1;
            clearTimeout(resizeTimerRef.current);
            clearTimeout(heightWarningRef.current);
            heightWarningRef.current = undefined;
            pendingRenderRef.current = false;
            chart.off();
            chart.destroy();
            resetEvents();
            if (chartRef.current === chart) chartRef.current = null;
            if (functionContext.chart === chart) functionContext.chart = null;
        };
        // Theme changes recreate the runtime so extension interactions do not retain stale token values.
    }, [emitEvent, emitLazyEvent, resetEvents, getEventOptions, themeSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        const container = rootRef.current;
        if (!chart || !container || !tooltipBoundary) return;
        const tooltip = observeChartTooltip(container, tooltipBoundary, tooltipPadding, () =>
            usesNativeTooltipBounds(appliedSpecRef.current)
        );
        if (!tooltip) return;
        chart.on("tooltip:show", tooltip.schedule);
        chart.on("tooltip:hide", tooltip.hide);
        return () => {
            chart.off("tooltip:show", tooltip.schedule);
            chart.off("tooltip:hide", tooltip.hide);
            tooltip.disconnect();
        };
    }, [themeSignal, tooltipBoundary, tooltipPadding]);

    const previousOptionsSignal = useRef(optionsSignal);
    useEffect(() => {
        const chart = chartRef.current;
        if (!chart) return;
        if (previousOptionsSignal.current !== optionsSignal) clearSelection();
        previousOptionsSignal.current = optionsSignal;
        void renderChart(chart, generationRef.current);
        // Signals cover deep changes without rendering again on Dash event updates.
    }, [layoutSignal, optionsSignal, themeSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useResizeObserver(
        () => rootRef.current,
        (entry) => {
            clearTimeout(resizeTimerRef.current);
            if (entry.contentRect.width <= 0 || entry.contentRect.height <= 0) {
                checkContainerHeight();
                return;
            }
            clearTimeout(heightWarningRef.current);
            heightWarningRef.current = undefined;
            resizeTimerRef.current = setTimeout(() => {
                const chart = chartRef.current;
                if (!chart) return;
                const generation = generationRef.current;
                if (pendingRenderRef.current) {
                    void renderChart(chart, generation);
                    return;
                }

                const request = renderRequestRef.current;
                renderQueueRef.current = renderQueueRef.current.then(async () => {
                    const isCurrentChart = () => generation === generationRef.current && chart === chartRef.current;
                    if (!isCurrentChart() || request !== renderRequestRef.current) return;
                    const spec = appliedSpecRef.current;
                    const failedSize = failedSizeRef.current;
                    if (failedSize) {
                        const rawOptions = optionsRef.current;
                        const size = measureChart(rootRef.current, responsiveRef.current === true ? {} : rawOptions);
                        if (size && !sameSize(failedSize, size)) void renderChart(chart, generation);
                        return;
                    }
                    if (spec?.autoFit !== true) return;
                    const size = measureChart(rootRef.current, spec);
                    if (!size || sameSize(renderedSizeRef.current, size)) return;
                    await resizeChart(chart, size, generation);
                });
            }, RESIZE_DELAY_MS);
        },
        [layoutSignal, themeSignal],
        resolveResponsive(responsive, options)
    );

    const { exporting, exportImage } = useImageExport<ChartImageExportConfig>(
        imageExport,
        exportRequest,
        `${themeSignal}:${layoutSignal}:${optionsSignal}`,
        async (config, isCurrent) => {
            const chart = chartRef.current;
            if (!chart) return;
            const { format = "png", filename = "chart", quality = 0.92, pixelRatio = 1 } = config;
            const normalizedQuality = Math.min(1, Math.max(0, quality));
            const normalizedPixelRatio = Number.isFinite(pixelRatio) ? Math.max(0.1, pixelRatio) : 1;
            const generation = generationRef.current;
            const task = renderQueueRef.current.then(async () => {
                if (!isCurrent()) return;
                const spec = appliedSpecRef.current;
                if (hasResizeObserver && spec?.autoFit === true) {
                    const size = measureChart(rootRef.current, spec);
                    if (size && !sameSize(renderedSizeRef.current, size)) await resizeChart(chart, size, generation);
                }
                if (!isCurrent()) return;
                const contextCanvas = chart.getContext().canvas;
                if (!appliedSpecRef.current || !contextCanvas || pendingRenderRef.current) {
                    throw new Error("G2 canvas is unavailable for image export.");
                }
                const dataUrl = rasterizeChart(
                    contextCanvas,
                    normalizedPixelRatio,
                    EXPORT_MIME_TYPES[format],
                    normalizedQuality
                );
                if (isCurrent()) downloadDataUrl(dataUrl, `${filename}.${format}`);
            });
            // Report errors to the export hook without blocking subsequent renders.
            renderQueueRef.current = task.catch((): void => undefined);
            return task;
        }
    );

    const rootStyle = {
        width: "100%",
        ...(typeof options.height === "number" && { "--dac-chart-default-height": `${options.height}px` }),
        ...style,
    } as React.CSSProperties;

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
            data-dac-chart=""
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <div style={{ position: "relative", isolation: "isolate", width: "100%", height: "100%" }}>
                <div ref={rootRef} style={{ position: "absolute", inset: 0 }} />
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
