import { Chart as G2Chart, ChartEvent, PLOT_CLASS_NAME } from "@antv/g2";
import isEqual from "lodash/isEqual";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { ChartEventData, ChartProps } from "props/chart";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import "./Chart.css";

const RESERVED_CONFIG = new Set(["container", "canvas", "renderer", "plugins", "lib", "createCanvas"]);
const SELECTION_EVENTS = [
    "element:select",
    "element:unselect",
    "brush:end",
    "brush:remove",
    "brush:filter",
    "brushAxis:highlight",
    "brushAxis:remove",
];
const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const finiteCoordinate = (...values: unknown[]) =>
    values.find((value) => typeof value === "number" && Number.isFinite(value)) as number | undefined;

const getSystemDark = (container?: HTMLElement | null) => {
    if (typeof document === "undefined") return false;
    const root = document.documentElement;
    const usageTheme = root.dataset.usageTheme ?? root.dataset.theme;
    if (usageTheme === "dark" || root.classList.contains("dark")) return true;
    if (usageTheme === "light" || root.classList.contains("light")) return false;

    const colorScheme = window.getComputedStyle(container ?? root).colorScheme;
    if (colorScheme === "dark") return true;
    if (colorScheme === "light") return false;
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
};

const useSystemDark = (containerRef: React.RefObject<HTMLElement | null>) => {
    const [dark, setDark] = useState(() => getSystemDark());

    useEffect(() => {
        const media = window.matchMedia("(prefers-color-scheme: dark)");
        const sync = () => setDark(getSystemDark(containerRef.current));
        const observer = new MutationObserver(sync);
        let element: HTMLElement | null = containerRef.current;
        const observed = new Set<HTMLElement>();
        while (element) {
            if (!observed.has(element)) {
                observer.observe(element, {
                    attributes: true,
                    attributeFilter: ["class", "style", "data-theme", "data-usage-theme"],
                });
                observed.add(element);
            }
            element = element.parentElement;
        }
        media.addEventListener("change", sync);
        sync();

        return () => {
            observer.disconnect();
            media.removeEventListener("change", sync);
        };
    }, [containerRef]);

    return dark;
};

const normalizeEvent = (eventName: string, event: unknown): ChartEventData => {
    const source = event && typeof event === "object" ? (event as Record<string, any>) : {}; // eslint-disable-line @typescript-eslint/no-explicit-any
    const eventData = source.data && typeof source.data === "object" ? source.data : undefined;
    const client = source.client && typeof source.client === "object" ? source.client : undefined;
    const pointX = finiteCoordinate(client?.x, source.offsetX, source.x);
    const pointY = finiteCoordinate(client?.y, source.offsetY, source.y);
    const data = sanitizeForDash(eventData && "data" in eventData ? eventData.data : eventData);
    const selection = sanitizeForDash(eventData?.selection);

    return {
        event: eventName,
        ...(data === undefined ? {} : { data }),
        ...(selection === undefined ? {} : { selection }),
        ...(pointX === undefined || pointY === undefined ? {} : { point: { x: pointX, y: pointY } }),
        timestamp: Date.now(),
    };
};

const cleanConfig = (config: ChartProps["config"] = {}) =>
    Object.fromEntries(Object.entries(config).filter(([name]) => !RESERVED_CONFIG.has(name)));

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
    Object.prototype.hasOwnProperty.call(previous, "data") &&
    Object.prototype.hasOwnProperty.call(next, "data") &&
    !hasNestedData(previous) &&
    !hasNestedData(next) &&
    !isEqual(previous.data, next.data) &&
    isEqual(withoutData(previous), withoutData(next));

const resolveResponsive = (
    responsive: ChartProps["responsive"],
    config: Record<string, unknown>,
    figure: Record<string, unknown>
) => {
    if (responsive === true || responsive === false) return responsive;
    const explicit = figure.autoFit ?? config.autoFit;
    if (typeof explicit === "boolean") return explicit;
    return !(
        typeof (figure.width ?? config.width) === "number" && typeof (figure.height ?? config.height) === "number"
    );
};

/** G2 runtime adapter. */
const Chart = (props: ChartProps) => {
    const {
        id,
        className,
        style,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        figure,
        config = {},
        responsive = "auto",
        clear_on_unhover = false,
        clickData: _clickData,
        hoverData: _hoverData,
        selectedData: _selectedData,
        relayoutData: _relayoutData,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    void _clickData;
    void _hoverData;
    void _selectedData;
    void _relayoutData;

    const rootRef = useRef<HTMLDivElement>(null);
    const systemDark = useSystemDark(rootRef);
    const systemDarkRef = useRef(systemDark);
    const chartRef = useRef<InstanceType<typeof G2Chart> | null>(null);
    const figureRef = useRef(figure);
    const configRef = useRef(config);
    const propsRef = useRef(props);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const responsiveRef = useRef(responsive);
    const appliedFigureRef = useRef<Record<string, any> | null>(null); // eslint-disable-line @typescript-eslint/no-explicit-any
    const appliedSpecRef = useRef<Record<string, unknown> | null>(null);
    const appliedThemeRef = useRef<unknown>(undefined);
    const generationRef = useRef(0);
    const functionContextRef = useRef<Record<string, unknown>>({ component: "Chart", id, props, chart: null });
    const figureSignal = useDeepCompareSignal(figure);
    const configSignal = useDeepCompareSignal({ config, responsive });

    figureRef.current = figure;
    configRef.current = config;
    propsRef.current = props;
    setPropsRef.current = setProps;
    clearOnUnhoverRef.current = clear_on_unhover;
    responsiveRef.current = responsive;
    systemDarkRef.current = systemDark;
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

    const getResolvedSpec = (chart: InstanceType<typeof G2Chart>) => {
        const resolvedConfig = resolveProp(cleanConfig(configRef.current), functionContextRef.current) as Record<
            string,
            unknown
        >;
        const resolvedFigure = resolveProp(figureRef.current, functionContextRef.current) as Record<string, unknown>;
        const autoFit = resolveResponsive(responsiveRef.current, resolvedConfig, resolvedFigure);
        const spec: Record<string, unknown> = { ...resolvedConfig, ...resolvedFigure, autoFit };
        if (spec.theme === undefined) spec.theme = systemDarkRef.current ? "classicDark" : "classic";
        if (responsiveRef.current === true) {
            delete spec.width;
            delete spec.height;
        }
        functionContextRef.current.chart = chart;
        return spec;
    };

    const renderChart = (chart: InstanceType<typeof G2Chart>, spec: Record<string, unknown>, generation: number) => {
        chart.options(spec as never);
        appliedFigureRef.current = figureRef.current;
        appliedSpecRef.current = spec;
        appliedThemeRef.current = spec.theme;
        void chart.render().catch((error) => {
            if (generation === generationRef.current) {
                console.error(`Chart${id ? ` "${id}"` : ""} failed to render.`, error);
            }
        });
    };

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const generation = ++generationRef.current;
        const initialConfig = cleanConfig(configRef.current);
        const autoFit = resolveResponsive(responsiveRef.current, initialConfig, figureRef.current);
        const chart = new G2Chart({ container, autoFit });
        const functionContext = functionContextRef.current;
        chartRef.current = chart;
        functionContext.chart = chart;

        chart.on("element:click", (event) => {
            setPropsRef.current?.({ clickData: normalizeEvent("element:click", event) });
        });
        chart.on("plot:click", (event) => {
            const source = event && typeof event === "object" ? (event as Record<string, any>) : {}; // eslint-disable-line @typescript-eslint/no-explicit-any
            if (source.target?.className === PLOT_CLASS_NAME) {
                setPropsRef.current?.({ clickData: null });
            }
        });
        chart.on("element:pointerover", (event) => {
            setPropsRef.current?.({ hoverData: normalizeEvent("element:pointerover", event) });
        });
        chart.on("element:pointerout", () => {
            if (clearOnUnhoverRef.current) setPropsRef.current?.({ hoverData: null });
        });
        SELECTION_EVENTS.forEach((eventName) => {
            chart.on(eventName, (event) => {
                setPropsRef.current?.({ selectedData: normalizeEvent(eventName, event) });
            });
        });
        chart.on(ChartEvent.AFTER_CHANGE_SIZE, () => {
            const bounds = container.getBoundingClientRect();
            setPropsRef.current?.({
                relayoutData: {
                    event: "afterchangesize",
                    width: bounds.width,
                    height: bounds.height,
                    responsive: Boolean(chart.options().autoFit),
                    timestamp: Date.now(),
                },
            });
        });

        renderChart(chart, getResolvedSpec(chart), generation);

        return () => {
            generationRef.current += 1;
            chart.off();
            chart.destroy();
            if (chartRef.current === chart) chartRef.current = null;
            if (functionContext.chart === chart) functionContext.chart = null;
        };
        // configSignal intentionally represents a deep comparison of config and responsive.
    }, [configSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        if (!chart || isEqual(appliedFigureRef.current, figureRef.current)) return;
        const spec = getResolvedSpec(chart);
        if (canChangeData(appliedSpecRef.current, spec)) {
            appliedFigureRef.current = figureRef.current;
            appliedSpecRef.current = spec;
            void chart.changeData(spec.data).catch((error) => {
                if (chart === chartRef.current) {
                    console.error(`Chart${id ? ` "${id}"` : ""} failed to update data.`, error);
                }
            });
            return;
        }
        renderChart(chart, spec, generationRef.current);
        // figureSignal intentionally represents a deep comparison of figure.
    }, [figureSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        if (!chart) return;
        const spec = getResolvedSpec(chart);
        if (isEqual(appliedThemeRef.current, spec.theme)) return;
        renderChart(chart, spec, generationRef.current);
    }, [systemDark]); // eslint-disable-line react-hooks/exhaustive-deps

    const clean = cleanConfig(config);
    const explicitHeight = style?.height ?? figure.height ?? clean.height ?? 450;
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
            data-dac-chart-theme={systemDark ? "dark" : "light"}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Chart;
