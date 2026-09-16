import React, { useEffect, useRef, useState } from "react";
import { Graph, type GraphOptions, type GraphData, type NodeData, type IElementEvent } from "@antv/g6";
import { Alert, theme } from "antd";
import useLocale from "antd/es/locale/useLocale";
import { useDeepCompareEffect } from "ahooks";
import merge from "lodash/merge";
import isEqual from "lodash/isEqual";
import { G6Props } from "props/extensions/G6";
import { serializeGraphData } from "utils/graph";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { omit } from "utils/object";
import { isDarkColor } from "utils/theme";
import { applyG6PresetOptions, prepareG6Preset, registerG6PresetExtensions } from "./g6Presets";

registerG6PresetExtensions();

const EMPTY_DATA = { nodes: [], edges: [], combos: [] };
const EMPTY_OPTIONS = {};
const ELEMENTS = ["node", "edge", "combo"] as const;

/** Own the graph lifecycle; event payloads never expose G6 instances or DOM nodes. */
const G6 = ({
    data = EMPTY_DATA,
    options = EMPTY_OPTIONS,
    responsive = true,
    clear_on_unhover = false,
    id,
    style,
    className,
    setProps,
    loading_state,
    ...attributes
}: G6Props) => {
    const root = useRef<HTMLDivElement>(null);
    const graphRef = useRef<Graph | undefined>(undefined);
    const callbacks = useRef({ setProps, clear_on_unhover });
    callbacks.current = { setProps, clear_on_unhover };
    const pending = useRef(Promise.resolve());
    const revision = useRef(0);
    const resizeRevision = useRef(0);
    const lastSelection = useRef("");
    const previousPresentation = useRef<{ structure: unknown; transforms: unknown; palette: unknown } | undefined>(
        undefined
    );
    const [error, setError] = useState(false);
    const { token } = theme.useToken();
    const [, locale = "en_US"] = useLocale("Table");

    useEffect(() => {
        const graph = new Graph({ container: root.current!, animation: false, autoResize: false });
        graphRef.current = graph;
        for (const elementType of ELEMENTS) {
            for (const action of ["click", "pointerenter"] as const) {
                graph.on(`${elementType}:${action}`, (event) => {
                    const id = (event as IElementEvent).target.id;
                    callbacks.current.setProps?.({
                        [action === "click" ? "clickData" : "hoverData"]: {
                            event: `${elementType}:${action}`,
                            elementType,
                            id,
                            data: serializeGraphData(graph.getElementData(id)),
                            timestamp: Date.now(),
                        },
                    });
                });
            }
            graph.on(`${elementType}:pointerleave`, () => {
                if (callbacks.current.clear_on_unhover) callbacks.current.setProps?.({ hoverData: null });
            });
            graph.on(`${elementType}:dragend`, () => {
                callbacks.current.setProps?.({ relayoutData: serializeGraphData(graph.getData()) });
            });
        }
        graph.on("canvas:click", () => callbacks.current.setProps?.({ clickData: null }));
        graph.on("afterlayout", () =>
            callbacks.current.setProps?.({ relayoutData: serializeGraphData(graph.getData()) })
        );
        graph.on("afterdraw", () => {
            const selection = serializeGraphData({
                nodes: graph.getElementDataByState("node", "selected"),
                edges: graph.getElementDataByState("edge", "selected"),
                combos: graph.getElementDataByState("combo", "selected"),
            });
            const key = JSON.stringify(selection);
            if (key !== lastSelection.current) {
                lastSelection.current = key;
                callbacks.current.setProps?.({ selectedData: selection });
            }
        });
        return () => {
            revision.current += 1;
            graphRef.current = undefined;
            graph.destroy();
        };
    }, []);

    useDeepCompareEffect(() => {
        const graph = graphRef.current;
        if (!graph) return;
        const version = ++revision.current;
        // Serialize async layouts; discard superseded work before it starts.
        pending.current = pending.current.then(async () => {
            if (graph.destroyed || version !== revision.current) return;
            try {
                const rawOptions = resolveProp(
                    omit(["container", "canvas", "renderer", "data", "autoResize"], options),
                    {
                        token,
                        locale,
                    }
                ) as GraphOptions;
                const requestedTheme = rawOptions.theme as unknown;
                const activeTheme =
                    typeof requestedTheme === "function"
                        ? requestedTheme(graph.getTheme())
                        : (requestedTheme ?? (isDarkColor(token.colorBgContainer) ? "dark" : "light"));
                const palette =
                    (activeTheme === "light" || activeTheme === "dark") &&
                    (activeTheme === "dark") !== isDarkColor(token.colorBgContainer)
                        ? theme.getDesignToken({
                              algorithm: activeTheme === "dark" ? theme.darkAlgorithm : theme.defaultAlgorithm,
                              token: { fontFamily: token.fontFamily, colorPrimary: token.colorPrimary },
                          })
                        : token;
                const resolved = applyG6PresetOptions({ ...rawOptions, theme: activeTheme }, graph, locale, palette);
                const labelStyle = {
                    fontFamily: palette.fontFamily,
                    labelFontFamily: palette.fontFamily,
                    badgeFontFamily: palette.fontFamily,
                    labelFill: palette.colorText,
                    labelFontSize: palette.fontSize,
                };
                await prepareG6Preset(resolved);
                if (graph.destroyed || version !== revision.current) return;
                const themed = merge(
                    {},
                    {
                        animation: false,
                        theme: activeTheme,
                        background: palette.colorBgContainer,
                        autoFit: "view",
                        padding: 24,
                        behaviors: ["drag-canvas", "zoom-canvas", "drag-element", "click-select"],
                        // G6 patches options, so removed declarative lists need explicit resets.
                        plugins: [],
                        transforms: [],
                        layout: [],
                        node: {
                            style: {
                                ...labelStyle,
                                fill: palette.colorPrimary,
                                labelText: (datum: NodeData) => datum.data?.label ?? datum.id,
                            },
                        },
                        edge: { style: { ...labelStyle, stroke: palette.colorBorder } },
                        combo: {
                            style: { ...labelStyle, fill: palette.colorFillSecondary, stroke: palette.colorBorder },
                        },
                    },
                    resolved
                );
                // Theme defaults must not override data styles or disappear for style callbacks.
                for (const element of ELEMENTS) {
                    const configured = resolved[element]?.style;
                    const defaults = {
                        ...labelStyle,
                        ...(element === "node"
                            ? {
                                  fill: palette.colorPrimary,
                                  labelText: (datum: NodeData) => datum.data?.label ?? datum.id,
                              }
                            : element === "edge"
                              ? { stroke: palette.colorBorder }
                              : { fill: palette.colorFillSecondary, stroke: palette.colorBorder }),
                    };
                    const fallback = (datum: any) =>
                        Object.fromEntries(
                            Object.entries(defaults).map(([key, value]) => [
                                key,
                                datum.style?.[key] ?? (typeof value === "function" ? value(datum) : value),
                            ])
                        );
                    themed[element].style =
                        typeof configured === "function"
                            ? function (datum: any) {
                                  return { ...fallback(datum), ...configured.call(this, datum) };
                              }
                            : {
                                  ...Object.fromEntries(
                                      Object.keys(defaults).map((key) => [key, (datum: any) => fallback(datum)[key]])
                                  ),
                                  ...configured,
                              };
                }
                // Arrays are replacement configuration, not index-wise merged lists.
                for (const name of ["behaviors", "plugins", "transforms", "layout"] as const) {
                    if (name in resolved) Object.assign(themed, { [name]: resolved[name] });
                }
                const presentation = {
                    structure: {
                        layout: (Array.isArray(themed.layout) ? themed.layout : [themed.layout]).map(
                            (item: { type?: string }) => item?.type
                        ),
                        elements: ELEMENTS.map((element) => themed[element]?.type),
                    },
                    transforms: themed.transforms,
                    palette: [
                        activeTheme,
                        palette.colorBgContainer,
                        palette.colorText,
                        palette.colorBorder,
                        palette.colorPrimary,
                        palette.colorFillSecondary,
                        palette.fontFamily,
                        palette.fontSize,
                    ],
                };
                const previous = previousPresentation.current;
                // G6 merges existing node data: old combo membership and computed styles survive setData.
                // Recreate elements across scenes/themes while retaining incremental updates within a scene.
                if (previous && !isEqual(previous, presentation)) {
                    await graph.clear();
                    if (!isEqual(previous.structure, presentation.structure)) {
                        await graph.zoomTo(typeof resolved.zoom === "number" ? resolved.zoom : 1, false);
                        await graph.translateTo([0, 0], false);
                    }
                }
                previousPresentation.current = presentation;
                graph.setOptions({ ...themed, autoResize: false });
                graph.setData(JSON.parse(JSON.stringify(data)) as GraphData);
                if (responsive && root.current) graph.setSize(root.current.clientWidth, root.current.clientHeight);
                await graph.render();
                // G6 setOptions does not propagate background changes to the underlying G canvases.
                // Keep both rendering and export configuration in sync, including the background layer.
                if (!graph.destroyed && version === revision.current) {
                    const canvas = graph.getCanvas();
                    canvas.getConfig().background = themed.background;
                    const backgroundLayer = canvas.getLayer("background");
                    for (const layer of new Set(Object.values(canvas.getLayers()))) {
                        const background = layer === backgroundLayer ? themed.background : undefined;
                        if (layer.getConfig().background === background) continue;
                        layer.getConfig().background = background;
                        layer.getRenderingService().dirty();
                        layer.render();
                    }
                }
                if (!graph.destroyed && version === revision.current) setError(false);
            } catch (reason) {
                if (!graph.destroyed && version === revision.current) {
                    setError(true);
                    console.error("G6 failed to render.", reason);
                }
            }
        });
    }, [data, options, token, locale, responsive]);

    useEffect(() => {
        if (!responsive || !root.current) return;
        const observer = new ResizeObserver(([entry]) => {
            const graph = graphRef.current;
            const { width, height } = entry.contentRect;
            if (!graph || graph.destroyed || width <= 0 || height <= 0) return;
            const version = ++resizeRevision.current;
            pending.current = pending.current
                .then(async () => {
                    if (graph.destroyed || version !== resizeRevision.current) return;
                    graph.setSize(width, height);
                    const fit = graph.getOptions().autoFit;
                    const kind = typeof fit === "string" ? fit : fit && fit.type;
                    if (kind === "view") {
                        await graph.fitView(
                            typeof fit === "object" && fit.type === "view" ? fit.options : undefined,
                            false
                        );
                    } else if (kind === "center") {
                        await graph.fitCenter(false);
                    }
                })
                .catch((reason) => {
                    if (!graph.destroyed) console.error("G6 failed to resize.", reason);
                });
        });
        observer.observe(root.current);
        return () => observer.disconnect();
    }, [responsive]);

    return (
        <div
            {...omit(["clickData", "hoverData", "selectedData", "relayoutData"], attributes)}
            id={id}
            className={className}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            style={{
                position: "relative",
                minWidth: 0,
                height: 450,
                width: "100%",
                background: token.colorBgContainer,
                fontFamily: token.fontFamily,
                ...style,
            }}
        >
            <div
                ref={root}
                onPointerLeave={() => {
                    if (clear_on_unhover) setProps?.({ hoverData: null });
                }}
                style={{ width: "100%", height: "100%" }}
            />
            {error && (
                <Alert
                    type="error"
                    title={
                        locale.toLowerCase().startsWith("zh")
                            ? "图形渲染失败，请检查配置。"
                            : "Unable to render the graph. Check its configuration."
                    }
                    style={{ position: "absolute", inset: 12, bottom: "auto" }}
                />
            )}
        </div>
    );
};

export default G6;
