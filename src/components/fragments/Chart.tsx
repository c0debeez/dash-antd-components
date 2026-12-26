import antdTheme from "antd/es/theme";
import React, { useEffect, useMemo, useRef } from "react";
import type { ChartImageExportConfig, ChartProps } from "props/extensions/Chart";
import { useDashEventPublisher } from "utils/dashEvents";
import { getLoadingState } from "utils/dash3";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { useResizeObserver } from "utils/useResizeObserver";
import { useImageExport } from "./useImageExport";
import ImageExportButton from "./ImageExportButton";
import { getDefaultTheme, isRecord, resolveResponsive, type ChartConfig } from "./chart/options";
import { ChartRuntime } from "./chart/runtime";
import "./Chart.css";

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
    const runtimeRef = useRef<ChartRuntime | null>(null);

    const setPropsRef = useRef(setProps);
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
    const config: ChartConfig = {
        options,
        token,
        responsive,
        imageExport: Boolean(imageExport),
        defaultTheme,
        layoutSignal,
        optionsSignal,
    };
    const configRef = useRef(config);
    configRef.current = config;
    const context = useRef<Record<string, unknown>>({ component: "Chart", id, props });
    context.current.id = id;
    context.current.props = props;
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
        if (!container) return;
        const runtime = new ChartRuntime(
            container,
            configRef.current,
            {
                emit: emitEvent,
                emitLazy: emitLazyEvent,
                getOptions: getEventOptions,
                onSelection: (selectionState) => setPropsRef.current?.({ selectionState }),
            },
            context.current
        );
        runtimeRef.current = runtime;
        return () => {
            runtime.destroy();
            runtimeRef.current = null;
            resetEvents();
        };
    }, [themeSignal, emitEvent, emitLazyEvent, getEventOptions, resetEvents]);

    const lastTheme = useRef(themeSignal);
    useEffect(() => {
        runtimeRef.current?.syncSelection(_selectionState, lastTheme.current !== themeSignal);
        lastTheme.current = themeSignal;
    }, [_selectionState, themeSignal]);

    useEffect(() => {
        runtimeRef.current?.setTooltip(tooltipBoundary, tooltipPadding);
    }, [themeSignal, tooltipBoundary, tooltipPadding]);

    useEffect(() => {
        void runtimeRef.current?.update(configRef.current);
    }, [layoutSignal, optionsSignal, themeSignal]);

    useResizeObserver(
        () => rootRef.current,
        ({ contentRect }) => runtimeRef.current?.resize(contentRect.width, contentRect.height),
        [layoutSignal, themeSignal],
        resolveResponsive(responsive, options)
    );

    const { exporting, exportImage } = useImageExport<ChartImageExportConfig>(
        imageExport,
        exportRequest,
        `${themeSignal}:${layoutSignal}:${optionsSignal}`,
        async (config, isCurrent) => runtimeRef.current?.exportImage(config, isCurrent)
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
