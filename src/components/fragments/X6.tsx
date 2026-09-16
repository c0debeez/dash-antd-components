import React, { useEffect, useRef, useState } from "react";
import {
    Graph,
    Shape,
    Selection,
    History,
    Keyboard,
    Snapline,
    Transform,
    Clipboard,
    type Cell,
    type GraphManual,
} from "@antv/x6";
import { Alert, Button, Tooltip, theme } from "antd";
import useLocale from "antd/es/locale/useLocale";
import UndoOutlined from "@ant-design/icons/UndoOutlined";
import RedoOutlined from "@ant-design/icons/RedoOutlined";
import ZoomInOutlined from "@ant-design/icons/ZoomInOutlined";
import ZoomOutOutlined from "@ant-design/icons/ZoomOutOutlined";
import FullscreenOutlined from "@ant-design/icons/FullscreenOutlined";
import DeleteOutlined from "@ant-design/icons/DeleteOutlined";
import { useDeepCompareEffect } from "ahooks";
import merge from "lodash/merge";
import isEqual from "lodash/isEqual";
import { X6Props, X6Data } from "props/extensions/X6";
import { getLoadingState } from "utils/dash3";
import { serializeGraphData } from "utils/graph";
import { resolveProp } from "utils/funcs";
import { omit } from "utils/object";
import "./X6.css";

const EMPTY_DATA: X6Data = { cells: [] };
const EMPTY_OPTIONS = {};
const LABELS = {
    en: {
        undo: "Undo",
        redo: "Redo",
        zoomIn: "Zoom in",
        zoomOut: "Zoom out",
        fitView: "Fit to view",
        remove: "Delete selection",
        error: "Unable to render the diagram. Check its data and configuration.",
    },
    zh: {
        undo: "撤销",
        redo: "重做",
        zoomIn: "放大",
        zoomOut: "缩小",
        fitView: "适应画布",
        remove: "删除所选元素",
        error: "图形渲染失败，请检查数据与配置。",
    },
};
const NODE_ATTRS = {
    body: { fill: "var(--dac-x6-node-fill)", stroke: "var(--dac-x6-border)" },
    label: { fill: "var(--dac-x6-text)", fontFamily: "var(--dac-x6-font)", fontSize: "var(--dac-x6-font-size)" },
};
const EDGE_ATTRS = { line: { stroke: "var(--dac-x6-text-secondary)" } };
const EDGE_LABEL = merge({}, Shape.Edge.defaultLabel, {
    attrs: {
        text: { fill: "var(--dac-x6-text)", fontFamily: "var(--dac-x6-font)", fontSize: "var(--dac-x6-font-size)" },
        rect: { fill: "var(--dac-x6-background)" },
    },
});

const themedData = (data: X6Data) => {
    const cells = data.cells ?? [
        ...(data.nodes ?? []).map((node) => ({ shape: "rect", ...node })),
        ...(data.edges ?? []).map((edge) => ({ shape: "edge", ...edge })),
    ];
    return {
        cells: cells.map((cell) => {
            const edge = "source" in cell || "target" in cell;
            return {
                ...cell,
                ...(edge ? { defaultLabel: merge({}, EDGE_LABEL, cell.defaultLabel) } : {}),
                attrs: merge({}, edge ? EDGE_ATTRS : NODE_ATTRS, cell.attrs),
            };
        }),
    };
};

const X6 = ({
    data = EMPTY_DATA,
    options = EMPTY_OPTIONS,
    plugins = EMPTY_OPTIONS,
    editable = true,
    toolbar = true,
    responsive = true,
    autoFit = "fit",
    labels,
    clear_on_unhover = false,
    id,
    className,
    style,
    setProps,
    loading_state,
    ...attributes
}: X6Props) => {
    const host = useRef<HTMLDivElement>(null);
    const root = useRef<HTMLDivElement>(null);
    const graphRef = useRef<Graph | null>(null);
    const snapshot = useRef<X6Data>(data);
    const input = useRef(data);
    if (!isEqual(input.current, data)) {
        input.current = data;
        snapshot.current = data;
    }
    const callbacks = useRef({ setProps, clear_on_unhover, autoFit });
    callbacks.current = { setProps, clear_on_unhover, autoFit };
    const context = useRef<Record<string, unknown>>({});
    const { token } = theme.useToken();
    const [, locale = "en_US"] = useLocale("Table");
    Object.assign(context.current, { token, locale });
    const text = { ...LABELS[locale.toLowerCase().startsWith("zh") ? "zh" : "en"], ...labels };
    const [error, setError] = useState(false);
    const [actions, setActions] = useState({ undo: false, redo: false, selected: false });
    const loading = getLoadingState(loading_state);
    const importData = useRef<(value: X6Data) => void>(() => undefined);
    const appliedData = useRef<X6Data | undefined>(undefined);

    const fit = (graph: Graph) => {
        if (callbacks.current.autoFit === "fit") graph.zoomToFit({ padding: 32, maxScale: 1 });
        else if (callbacks.current.autoFit === "center") graph.centerContent();
    };

    useDeepCompareEffect(() => {
        if (!root.current) return;
        let graph: Graph | undefined;
        let disposed = false;
        let importing = false;
        let queued = false;
        let lastSelection = "";
        const pluginConfig = {
            selection: true,
            history: true,
            keyboard: true,
            snapline: true,
            transform: false,
            clipboard: false,
            ...plugins,
        };
        try {
            const resolved = resolveProp(
                omit(["container", "model", "view", "width", "height", "autoResize", "async"], options),
                context.current
            ) as Partial<GraphManual>;
            graph = new Graph({
                ...merge(
                    {},
                    {
                        grid: { visible: true, size: 10 },
                        panning: { enabled: true, modifiers: "shift" },
                        mousewheel: { enabled: true, modifiers: ["ctrl", "meta"], zoomAtMousePosition: true },
                        connecting: {
                            allowBlank: false,
                            allowLoop: false,
                            createEdge: () => new Shape.Edge({ attrs: EDGE_ATTRS, defaultLabel: EDGE_LABEL }),
                        },
                    },
                    resolved
                ),
                container: root.current,
                width: root.current.clientWidth,
                height: root.current.clientHeight,
                autoResize: false,
                async: false,
                ...(!editable ? { interacting: false } : {}),
            });
            const instance = graph;
            graphRef.current = instance;
            context.current.graph = instance;
            const settings = (value: boolean | Record<string, unknown>) =>
                typeof value === "object" ? (resolveProp(value, context.current) as Record<string, unknown>) : {};
            if (pluginConfig.selection)
                instance.use(
                    new Selection({
                        rubberband: editable,
                        showNodeSelectionBox: true,
                        ...settings(pluginConfig.selection),
                        ...(!editable ? { movable: false } : {}),
                    })
                );
            if (pluginConfig.history) instance.use(new History(settings(pluginConfig.history)));
            if (pluginConfig.snapline)
                instance.use(new Snapline({ enabled: editable, ...settings(pluginConfig.snapline) }));
            if (pluginConfig.transform && editable)
                instance.use(new Transform({ resizing: true, rotating: true, ...settings(pluginConfig.transform) }));
            if (pluginConfig.clipboard && editable) instance.use(new Clipboard(settings(pluginConfig.clipboard)));
            if (pluginConfig.keyboard && editable) {
                instance.use(new Keyboard({ enabled: true, ...settings(pluginConfig.keyboard), global: false }));
                instance.bindKey(["ctrl+z", "meta+z"], () => {
                    instance.undo();
                    return false;
                });
                instance.bindKey(["ctrl+shift+z", "meta+shift+z", "ctrl+y"], () => {
                    instance.redo();
                    return false;
                });
                instance.bindKey(["backspace", "delete"], () => {
                    instance.removeCells(instance.getSelectedCells());
                    return false;
                });
                if (pluginConfig.clipboard) {
                    instance.bindKey(["ctrl+c", "meta+c"], () => {
                        instance.copy(instance.getSelectedCells());
                        return false;
                    });
                    instance.bindKey(["ctrl+x", "meta+x"], () => {
                        instance.cut(instance.getSelectedCells());
                        return false;
                    });
                    instance.bindKey(["ctrl+v", "meta+v"], () => {
                        instance.resetSelection(instance.paste({ offset: 24 }));
                        return false;
                    });
                }
            }
            const updateActions = () =>
                setActions({
                    undo: instance.canUndo(),
                    redo: instance.canRedo(),
                    selected: instance.getSelectedCells().length > 0,
                });
            const publishSelection = () => {
                if (importing || disposed) return;
                const value = { cells: instance.getSelectedCells().map((cell) => cell.toJSON()) };
                const key = JSON.stringify(value);
                if (key !== lastSelection) {
                    lastSelection = key;
                    callbacks.current.setProps?.({ selectedData: serializeGraphData(value) });
                }
                updateActions();
            };
            const publish = () => {
                if (importing || disposed || queued || instance.model.hasActiveBatch()) return;
                queued = true;
                queueMicrotask(() => {
                    queued = false;
                    if (disposed || importing || instance.model.hasActiveBatch()) return;
                    const next = instance.toJSON();
                    if (!isEqual(snapshot.current, next)) {
                        snapshot.current = next;
                        callbacks.current.setProps?.({ data: serializeGraphData(next) });
                    }
                    publishSelection();
                });
            };
            for (const name of ["cell:added", "cell:removed", "cell:changed", "batch:stop"] as const)
                instance.on(name, publish);
            instance.on("selection:changed", publishSelection);
            instance.on("history:change", updateActions);
            for (const name of ["cell:click", "cell:mouseenter"] as const) {
                instance.on(name, ({ cell }: { cell: Cell }) => {
                    callbacks.current.setProps?.({
                        [name === "cell:click" ? "clickData" : "hoverData"]: {
                            event: name,
                            id: cell.id,
                            elementType: cell.isNode() ? "node" : "edge",
                            data: serializeGraphData(cell.toJSON()),
                            timestamp: Date.now(),
                        },
                    });
                });
            }
            instance.on("cell:mouseleave", () => {
                if (callbacks.current.clear_on_unhover) callbacks.current.setProps?.({ hoverData: null });
            });
            instance.on("blank:click", () => callbacks.current.setProps?.({ clickData: null }));
            const publishViewport = () => {
                if (disposed) return;
                callbacks.current.setProps?.({
                    relayoutData: {
                        width: instance.options.width,
                        height: instance.options.height,
                        zoom: instance.zoom(),
                        translation: instance.translate(),
                    },
                });
            };
            for (const name of ["scale", "translate", "resize"] as const) instance.on(name, publishViewport);
            importData.current = (value) => {
                importing = true;
                try {
                    instance.fromJSON(themedData(value));
                    snapshot.current = value;
                    appliedData.current = value;
                    instance.cleanHistory();
                    fit(instance);
                    setError(false);
                } catch (reason) {
                    setError(true);
                    console.error("X6 failed to load data.", reason);
                } finally {
                    importing = false;
                }
                publishSelection();
            };
            importData.current(snapshot.current);
        } catch (reason) {
            setError(true);
            console.error("X6 failed to initialize.", reason);
        }
        return () => {
            disposed = true;
            importData.current = () => undefined;
            graphRef.current = null;
            delete context.current.graph;
            graph?.dispose();
        };
    }, [options, plugins, editable]);

    useDeepCompareEffect(() => {
        const graph = graphRef.current;
        if (graph && !isEqual(appliedData.current, data) && !isEqual(graph.toJSON(), data)) importData.current(data);
        appliedData.current = data;
    }, [data]);

    useEffect(() => {
        if (!responsive || !host.current) return;
        const observer = new ResizeObserver(([entry]) => {
            const graph = graphRef.current;
            if (graph && entry.contentRect.width > 0 && entry.contentRect.height > 0) {
                graph.resize(entry.contentRect.width, entry.contentRect.height);
                fit(graph);
            }
        });
        observer.observe(host.current);
        return () => observer.disconnect();
    }, [responsive]);

    const tools = [
        {
            key: "undo",
            icon: <UndoOutlined />,
            disabled: !editable || !actions.undo,
            run: (graph: Graph) => graph.undo(),
        },
        {
            key: "redo",
            icon: <RedoOutlined />,
            disabled: !editable || !actions.redo,
            run: (graph: Graph) => graph.redo(),
        },
        { key: "zoomIn", icon: <ZoomInOutlined />, run: (graph: Graph) => graph.zoom(0.1) },
        { key: "zoomOut", icon: <ZoomOutOutlined />, run: (graph: Graph) => graph.zoom(-0.1) },
        {
            key: "fitView",
            icon: <FullscreenOutlined />,
            run: (graph: Graph) => graph.zoomToFit({ padding: 32, maxScale: 1 }),
        },
        {
            key: "remove",
            icon: <DeleteOutlined />,
            disabled: !editable || !actions.selected,
            run: (graph: Graph) => graph.removeCells(graph.getSelectedCells()),
        },
    ] as const;
    return (
        <div
            ref={host}
            {...omit(
                [
                    "persistence",
                    "persisted_props",
                    "persistence_type",
                    "clickData",
                    "hoverData",
                    "selectedData",
                    "relayoutData",
                ],
                attributes
            )}
            id={id}
            className={`dac-x6 ${className ?? ""}`}
            data-dash-is-loading={loading || undefined}
            style={
                {
                    width: "100%",
                    height: 450,
                    background: token.colorBgContainer,
                    fontFamily: token.fontFamily,
                    fontSize: token.fontSize,
                    color: token.colorText,
                    "--dac-x6-background": token.colorBgContainer,
                    "--dac-x6-node-fill": token.colorBgElevated,
                    "--dac-x6-border": token.colorBorder,
                    "--dac-x6-text": token.colorText,
                    "--dac-x6-text-secondary": token.colorTextSecondary,
                    "--dac-x6-primary": token.colorPrimary,
                    "--dac-x6-font": token.fontFamily,
                    "--dac-x6-font-size": `${token.fontSize}px`,
                    ...style,
                } as React.CSSProperties
            }
        >
            <div
                ref={root}
                tabIndex={0}
                style={{ width: "100%", height: "100%" }}
                onPointerLeave={() => {
                    if (clear_on_unhover) setProps?.({ hoverData: null });
                }}
            />
            {toolbar && (
                <div className="dac-x6-toolbar" role="toolbar">
                    {tools.map((tool) => (
                        <Tooltip key={tool.key} title={text[tool.key]}>
                            <Button
                                type="text"
                                size="small"
                                icon={tool.icon}
                                aria-label={text[tool.key]}
                                data-x6-action={tool.key}
                                disabled={error || ("disabled" in tool && tool.disabled)}
                                onClick={() => {
                                    if (graphRef.current) tool.run(graphRef.current);
                                }}
                            />
                        </Tooltip>
                    ))}
                </div>
            )}
            {error && (
                <Alert
                    type="error"
                    title={text.error}
                    style={{ position: "absolute", inset: 12, bottom: "auto", zIndex: 11 }}
                />
            )}
        </div>
    );
};

export default X6;
