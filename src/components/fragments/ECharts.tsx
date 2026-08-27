import * as echarts from "echarts";
import type { EChartsType, ECElementEvent, SetOptionOpts } from "echarts";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import React, { useEffect, useMemo, useRef } from "react";
import type { EChartsEventData, EChartsProps } from "props/echarts";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { isDarkColor } from "utils/theme";

const finiteCoordinate = (...values: unknown[]) =>
    values.find((value) => typeof value === "number" && Number.isFinite(value)) as number | undefined;

const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const normalizeElementEvent = (eventName: string, event: ECElementEvent): EChartsEventData => {
    const source = event as ECElementEvent & {
        event?: { offsetX?: number; offsetY?: number; zrX?: number; zrY?: number };
    };
    const pointX = finiteCoordinate(source.event?.offsetX, source.event?.zrX);
    const pointY = finiteCoordinate(source.event?.offsetY, source.event?.zrY);

    return {
        event: eventName,
        ...(source.componentType === undefined ? {} : { componentType: source.componentType }),
        ...(source.seriesType === undefined ? {} : { seriesType: source.seriesType }),
        ...(source.seriesIndex === undefined ? {} : { seriesIndex: source.seriesIndex }),
        ...(source.seriesName === undefined ? {} : { seriesName: source.seriesName }),
        ...(source.name === undefined ? {} : { name: source.name }),
        ...(source.dataIndex === undefined ? {} : { dataIndex: source.dataIndex }),
        ...(source.data === undefined ? {} : { data: sanitizeForDash(source.data) }),
        ...(source.value === undefined ? {} : { value: sanitizeForDash(source.value) }),
        ...(pointX === undefined || pointY === undefined ? {} : { point: { x: pointX, y: pointY } }),
        timestamp: Date.now(),
    };
};

const resolveConfig = (config: EChartsProps["config"], dark: boolean, context: Record<string, unknown>) => {
    const resolved = resolveProp(config ?? {}, context) as Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const { theme = "auto", ...initOptions } = resolved;
    return {
        theme: theme === "auto" ? (dark ? "dark" : undefined) : theme,
        initOptions,
    };
};

/** Apache ECharts runtime adapter. */
const ECharts = (props: EChartsProps) => {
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
        responsive = true,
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
    const systemDark = isDarkColor(token.colorBgBase);
    const chartRef = useRef<EChartsType | null>(null);
    const optionsRef = useRef(options);
    const propsRef = useRef(props);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const responsiveRef = useRef(responsive);
    const appliedOptionsRef = useRef<Record<string, unknown> | null>(null);
    const functionContextRef = useRef<Record<string, unknown>>({ component: "ECharts", id, props, chart: null });
    const optionsSignal = useDeepCompareSignal(options);
    const configSignal = useDeepCompareSignal({ config, responsive });

    optionsRef.current = options;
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

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const context = functionContextRef.current;
        const resolvedConfig = resolveConfig(config, systemDark, context);
        const chart = echarts.init(container, resolvedConfig.theme, resolvedConfig.initOptions);
        chartRef.current = chart;
        context.chart = chart;

        const handleClick = (event: ECElementEvent) => {
            setPropsRef.current?.({ clickData: normalizeElementEvent("click", event) });
        };
        const handleHover = (event: ECElementEvent) => {
            setPropsRef.current?.({ hoverData: normalizeElementEvent("mouseover", event) });
        };
        const handleUnhover = () => {
            if (clearOnUnhoverRef.current) setPropsRef.current?.({ hoverData: null });
        };
        const handleSelection = (eventName: string) => (event: unknown) => {
            setPropsRef.current?.({
                selectedData: {
                    event: eventName,
                    data: sanitizeForDash(event),
                    timestamp: Date.now(),
                },
            });
        };
        const handleRelayout = (eventName: string) => (event: unknown) => {
            setPropsRef.current?.({
                relayoutData: {
                    event: eventName,
                    data: sanitizeForDash(event),
                    timestamp: Date.now(),
                },
            });
        };
        const handleCanvasClick = (event: { target?: unknown }) => {
            if (!event.target) setPropsRef.current?.({ clickData: null });
        };

        chart.on("click", handleClick);
        chart.on("mouseover", handleHover);
        chart.on("mouseout", handleUnhover);
        chart.on("globalout", handleUnhover);
        chart.on("brushselected", handleSelection("brushselected"));
        chart.on("selectchanged", handleSelection("selectchanged"));
        chart.on("datazoom", handleRelayout("datazoom"));
        chart.on("georoam", handleRelayout("georoam"));
        chart.on("graphroam", handleRelayout("graphroam"));
        chart.getZr().on("click", handleCanvasClick);

        const resolvedOptions = resolveProp(optionsRef.current, context) as Record<string, unknown>;
        chart.setOption(resolvedOptions, { notMerge: true } as SetOptionOpts);
        appliedOptionsRef.current = optionsRef.current;

        const resizeObserver = responsiveRef.current
            ? new ResizeObserver((entries) => {
                  const entry = entries[0];
                  if (!entry || chart.isDisposed()) return;
                  const { width, height } = entry.contentRect;
                  chart.resize({ width, height });
                  setPropsRef.current?.({
                      relayoutData: {
                          event: "resize",
                          width,
                          height,
                          timestamp: Date.now(),
                      },
                  });
              })
            : null;
        resizeObserver?.observe(container);

        return () => {
            resizeObserver?.disconnect();
            chart.getZr().off("click", handleCanvasClick);
            chart.off();
            chart.dispose();
            if (chartRef.current === chart) chartRef.current = null;
            if (context.chart === chart) context.chart = null;
        };
        // configSignal and systemDark intentionally recreate the ECharts instance.
    }, [configSignal, systemDark]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const chart = chartRef.current;
        if (!chart || chart.isDisposed() || isEqual(appliedOptionsRef.current, optionsRef.current)) return;
        const resolvedOptions = resolveProp(optionsRef.current, functionContextRef.current) as Record<string, unknown>;
        chart.setOption(resolvedOptions, { notMerge: false, lazyUpdate: true } as SetOptionOpts);
        appliedOptionsRef.current = optionsRef.current;
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal]);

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
            data-dac-echarts-theme={systemDark ? "dark" : "light"}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default ECharts;
