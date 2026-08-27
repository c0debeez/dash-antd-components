import { Chart as G2Chart, ChartEvent, PLOT_CLASS_NAME } from "@antv/g2";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import React, { useEffect, useMemo, useRef } from "react";
import type { G2EventData, G2Props } from "props/g2";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { isDarkColor } from "utils/theme";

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

const getDefaultTheme = (colorBgBase: string) => ({
    type: isDarkColor(colorBgBase) ? "classicDark" : "classic",
});

const finiteCoordinate = (...values: unknown[]) =>
    values.find((value) => typeof value === "number" && Number.isFinite(value)) as number | undefined;

const normalizeEvent = (eventName: string, event: unknown): G2EventData => {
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

const cleanConfig = (config: G2Props["config"] = {}) =>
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

const resolveResponsive = (
    responsive: G2Props["responsive"],
    config: Record<string, unknown>,
    options: Record<string, unknown>
) => {
    if (responsive === true || responsive === false) return responsive;
    const explicit = options.autoFit ?? config.autoFit;
    if (typeof explicit === "boolean") return explicit;
    return !(
        typeof (options.width ?? config.width) === "number" && typeof (options.height ?? config.height) === "number"
    );
};

/** G2 runtime adapter. */
const G2 = (props: G2Props) => {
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
        options,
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
    const chartRef = useRef<InstanceType<typeof G2Chart> | null>(null);
    const optionsRef = useRef(options);
    const defaultThemeRef = useRef(getDefaultTheme(token.colorBgBase));
    const configRef = useRef(config);
    const propsRef = useRef(props);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const responsiveRef = useRef(responsive);
    const appliedOptionsRef = useRef<Record<string, any> | null>(null); // eslint-disable-line @typescript-eslint/no-explicit-any
    const appliedSpecRef = useRef<Record<string, unknown> | null>(null);
    const appliedThemeRef = useRef<unknown>(undefined);
    const generationRef = useRef(0);
    const functionContextRef = useRef<Record<string, unknown>>({ component: "G2", id, props, chart: null });
    const optionsSignal = useDeepCompareSignal(options);
    const defaultTheme = getDefaultTheme(token.colorBgBase);
    const themeSignal = useDeepCompareSignal(defaultTheme);
    const configSignal = useDeepCompareSignal({ config, responsive });

    optionsRef.current = options;
    defaultThemeRef.current = defaultTheme;
    configRef.current = config;
    propsRef.current = props;
    setPropsRef.current = setProps;
    clearOnUnhoverRef.current = clear_on_unhover;
    responsiveRef.current = responsive;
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
        const resolvedOptions = resolveProp(optionsRef.current, functionContextRef.current) as Record<string, unknown>;
        const autoFit = resolveResponsive(responsiveRef.current, resolvedConfig, resolvedOptions);
        let spec: Record<string, unknown> = { ...resolvedConfig, ...resolvedOptions, autoFit };
        if (spec.theme === undefined) {
            spec.theme = defaultThemeRef.current;
        }
        if (responsiveRef.current === true) {
            delete spec.width;
            delete spec.height;
        }
        spec = withDataUpdateAnimation(spec);
        functionContextRef.current.chart = chart;
        return spec;
    };

    const renderChart = (chart: InstanceType<typeof G2Chart>, spec: Record<string, unknown>, generation: number) => {
        chart.options(spec as never);
        appliedOptionsRef.current = optionsRef.current;
        appliedSpecRef.current = spec;
        appliedThemeRef.current = spec.theme;
        void chart.render().catch((error) => {
            if (generation === generationRef.current) {
                console.error(`G2${id ? ` "${id}"` : ""} failed to render.`, error);
            }
        });
    };

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const generation = ++generationRef.current;
        const initialConfig = cleanConfig(configRef.current);
        const autoFit = resolveResponsive(responsiveRef.current, initialConfig, optionsRef.current);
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
        if (!chart || isEqual(appliedOptionsRef.current, optionsRef.current)) return;
        const spec = getResolvedSpec(chart);
        if (canChangeData(appliedSpecRef.current, spec)) {
            appliedOptionsRef.current = optionsRef.current;
            appliedSpecRef.current = spec;
            // changeData keeps the chart instance and lets G2 derive scale domains
            // and component transitions directly from the incoming data window.
            void chart.changeData(spec.data).catch((error) => {
                if (chart === chartRef.current) {
                    console.error(`G2${id ? ` "${id}"` : ""} failed to update data.`, error);
                }
            });
            return;
        }
        renderChart(chart, spec, generationRef.current);
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        if (!chart) return;
        const spec = getResolvedSpec(chart);
        if (isEqual(appliedThemeRef.current, spec.theme)) return;
        renderChart(chart, spec, generationRef.current);
    }, [themeSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    const clean = cleanConfig(config);
    const explicitHeight = style?.height ?? options.height ?? clean.height ?? 450;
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default G2;
