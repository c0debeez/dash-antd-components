import { Classic, ClassicDark } from "@antv/g2/esm/theme/index";
import type { GlobalToken } from "antd/es/theme";
import isEqual from "lodash/isEqual";
import cloneDeep from "lodash/cloneDeep";
import merge from "lodash/merge";
import type { ChartProps } from "props/extensions/Chart";
import { resolveProp } from "utils/funcs";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { resolveVisualizationFonts } from "utils/visualizationFonts";
import { getChartTheme } from "../chartTheme";

const AUTO_MARK_TYPE = "auto";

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

export const getDefaultTheme = (token: GlobalToken) => {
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

export const isRecord = (value: unknown): value is Record<string, unknown> =>
    Boolean(value) && typeof value === "object" && !Array.isArray(value);

export const resolveChartData = (data: unknown, context: Record<string, unknown>): unknown => {
    if (Array.isArray(data)) return data;
    if (isRecord(data) && Array.isArray(data.value)) {
        const { value, ...rest } = data;
        return { ...(resolveProp(rest, context) as Record<string, unknown>), value };
    }
    return resolveProp(data, context);
};

export const resolveChartSpec = (
    spec: Record<string, unknown>,
    context: Record<string, unknown>
): Record<string, unknown> => {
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

export const canChangeData = (previous: Record<string, unknown> | null, next: Record<string, unknown>) =>
    previous != null &&
    previous.type !== AUTO_MARK_TYPE &&
    next.type !== AUTO_MARK_TYPE &&
    Object.prototype.hasOwnProperty.call(previous, "data") &&
    Object.prototype.hasOwnProperty.call(next, "data") &&
    !hasNestedData(previous) &&
    !hasNestedData(next) &&
    !isEqual(previous.data, next.data) &&
    isEqual(withoutData(previous), withoutData(next));

export const resolveExtensionSpec = async (spec: Record<string, unknown>) => {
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

export const resolveResponsive = (responsive: ChartProps["responsive"], options: Record<string, unknown>) => {
    if (responsive === true || responsive === false) return responsive;
    const explicit = options.autoFit;
    if (typeof explicit === "boolean") return explicit;
    return !(typeof options.width === "number" && typeof options.height === "number");
};

const withImageExportMargin = (spec: Record<string, unknown>, enabled: boolean) => {
    if (!enabled) return spec;
    const margin = typeof spec.margin === "number" ? spec.margin : 0;
    const marginRight = typeof spec.marginRight === "number" ? spec.marginRight : margin;
    return { ...spec, marginRight: Math.max(marginRight, 30) };
};

export type ChartConfig = {
    options: Record<string, unknown>;
    responsive: ChartProps["responsive"];
    imageExport: boolean;
    token: GlobalToken;
    defaultTheme: ReturnType<typeof getDefaultTheme>;
    layoutSignal: number;
    optionsSignal: number;
};

export const getResolvedSpec = (
    rawOptions: Record<string, unknown>,
    context: Record<string, unknown>,
    container: HTMLDivElement,
    config: ChartConfig
) => {
    const { responsive, imageExport, token, defaultTheme } = config;
    // Engines may mutate their options; keep their working copy outside Dash state.
    const resolvedOptions = resolveChartSpec(cloneDeep(rawOptions), context);
    const autoFit = resolveResponsive(responsive, resolvedOptions);
    let spec: Record<string, unknown> = { ...resolvedOptions, autoFit };
    if (typeof spec.theme === "string") {
        spec.theme = getChartTheme(spec.theme, defaultTheme.type === "classicDark");
    }
    if (spec.theme === undefined) {
        spec.theme = defaultTheme;
    } else if (isRecord(spec.theme)) {
        // An explicit G2 theme must not inherit the opposite color scheme.
        const base = defaultTheme;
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
    if (responsive === true) {
        delete spec.width;
        delete spec.height;
    }
    spec = withImageExportMargin(spec, imageExport);
    spec = withMarkDefaults(spec, token);
    spec = withDataUpdateAnimation(spec);
    spec.theme = resolveVisualizationFonts(spec.theme, container);
    if (isRecord(spec.interaction)) {
        spec.interaction = resolveVisualizationFonts(spec.interaction, container);
    }
    return spec;
};
