import { ChartEvent, PLOT_CLASS_NAME, Runtime, extend, stdlib } from "@antv/g2";
import { plotlib as extensionPlotlib } from "@antv/g2-extension-plot";
import { ImageExporter } from "@antv/g";
import { Classic, ClassicDark } from "@antv/g2/esm/theme/index";
import { theme as antdTheme, type GlobalToken } from "antd";
import isEqual from "lodash/isEqual";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { G2EventData, G2Props } from "props/extensions/G2";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { isDarkColor } from "utils/theme";
import ImageExportButton from "./ImageExportButton";

const G2Chart = extend(Runtime, { ...stdlib(), ...extensionPlotlib() });
const RESERVED_CONFIG = new Set(["container", "canvas", "renderer", "plugins", "lib", "createCanvas"]);
const AUTO_MARK_TYPE = "auto";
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

const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const withFontFamily = (value: unknown, fontFamily: string): unknown => {
    if (!value || typeof value !== "object" || Array.isArray(value)) return value;

    const source = value as Record<string, unknown>;
    const themed = Object.fromEntries(
        Object.entries(source).map(([name, nested]) => [name, withFontFamily(nested, fontFamily)])
    );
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
    const dark = isDarkColor(token.colorBgBase);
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
    const { Auto } = await import(/* webpackChunkName: "async-g2-ava" */ "@antv/g2-extension-ava");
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

const withImageExportMargin = (spec: Record<string, unknown>, enabled: boolean) => {
    if (!enabled) return spec;
    const margin = typeof spec.margin === "number" ? spec.margin : 0;
    const marginRight = typeof spec.marginRight === "number" ? spec.marginRight : margin;
    return { ...spec, marginRight: Math.max(marginRight, 30) };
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
        options = {},
        config = {},
        responsive = "auto",
        clear_on_unhover = false,
        clickData: _clickData,
        hoverData: _hoverData,
        selectedData: _selectedData,
        relayoutData: _relayoutData,
        export: imageExport,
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
    const defaultThemeRef = useRef(getDefaultTheme(token));
    const configRef = useRef(config);
    const propsRef = useRef(props);
    const setPropsRef = useRef(setProps);
    const clearOnUnhoverRef = useRef(clear_on_unhover);
    const responsiveRef = useRef(responsive);
    const imageExportRef = useRef(imageExport);
    const appliedOptionsRef = useRef<Record<string, any> | null>(null); // eslint-disable-line @typescript-eslint/no-explicit-any
    const appliedSpecRef = useRef<Record<string, unknown> | null>(null);
    const generationRef = useRef(0);
    const renderRequestRef = useRef(0);
    const [exporting, setExporting] = useState(false);
    const functionContextRef = useRef<Record<string, unknown>>({ component: "G2", id, props, chart: null });
    const optionsSignal = useDeepCompareSignal(options);
    const defaultTheme = getDefaultTheme(token);
    const themeSignal = useDeepCompareSignal(defaultTheme);
    const configSignal = useDeepCompareSignal({ config, responsive, imageExport: Boolean(imageExport) });

    optionsRef.current = options;
    defaultThemeRef.current = defaultTheme;
    configRef.current = config;
    propsRef.current = props;
    setPropsRef.current = setProps;
    clearOnUnhoverRef.current = clear_on_unhover;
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
        functionContextRef.current.chart = chart;
        return spec;
    };

    const renderChart = async (
        chart: InstanceType<typeof G2Chart>,
        spec: Record<string, unknown>,
        generation: number
    ) => {
        const request = ++renderRequestRef.current;
        try {
            const runtimeSpec = await resolveExtensionSpec(spec);
            if (
                generation !== generationRef.current ||
                request !== renderRequestRef.current ||
                chart !== chartRef.current
            ) {
                return;
            }
            chart.options(runtimeSpec as never);
            appliedOptionsRef.current = optionsRef.current;
            appliedSpecRef.current = spec;
            await chart.render();
        } catch (error) {
            if (generation === generationRef.current && request === renderRequestRef.current) {
                console.error(`G2${id ? ` "${id}"` : ""} failed to render.`, error);
            }
        }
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

        void renderChart(chart, getResolvedSpec(chart), generation);

        return () => {
            generationRef.current += 1;
            chart.off();
            chart.destroy();
            if (chartRef.current === chart) chartRef.current = null;
            if (functionContext.chart === chart) functionContext.chart = null;
        };
        // Theme changes recreate the runtime so extension interactions do not retain stale token values.
        // configSignal and themeSignal intentionally represent deep comparisons.
    }, [configSignal, themeSignal]); // eslint-disable-line react-hooks/exhaustive-deps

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
        void renderChart(chart, spec, generationRef.current);
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    const exportImage = () => {
        const chart = chartRef.current;
        if (!chart || !imageExport || exporting) return;
        const config = imageExport === true ? {} : imageExport;
        const { format = "png", filename = "g2-chart", quality = 0.92, pixelRatio = 1 } = config;
        const normalizedQuality = Math.min(1, Math.max(0, quality));
        const normalizedPixelRatio = Math.max(0.1, pixelRatio);
        setExporting(true);

        void (async () => {
            const contextCanvas = chart.getContext().canvas;
            if (!contextCanvas) throw new Error("G2 canvas is unavailable for image export.");

            const exporter = new ImageExporter({ canvas: contextCanvas });
            const exportCanvas = scaleCanvas(await exporter.toCanvas(), normalizedPixelRatio);
            const dataUrl = exportCanvas.toDataURL(EXPORT_MIME_TYPES[format], normalizedQuality);
            exporter.downloadImage({ dataURL: dataUrl, name: filename });
        })()
            .catch((error: unknown) => {
                console.error(`G2${id ? ` "${id}"` : ""} failed to export image.`, error);
            })
            .finally(() => {
                setExporting(false);
            });
    };

    const clean = cleanConfig(config);
    const explicitHeight = style?.height ?? options.height ?? clean.height ?? 450;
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

export default G2;
