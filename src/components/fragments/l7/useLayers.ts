import { useState } from "react";
import {
    BaseLayer,
    CanvasLayer,
    CityBuildingLayer,
    GeometryLayer,
    HeatmapLayer,
    ImageLayer,
    LineLayer,
    PointLayer,
    PolygonLayer,
    RasterLayer,
    TileDebugLayer,
} from "@antv/l7-layers";
import type { GlobalToken } from "antd/es/theme/interface";
import { useDeepCompareEffect } from "ahooks";
import isEqual from "lodash/isEqual";
import type { L7EncodedLayer, L7Layer } from "props/extensions/L7";
import { resolveProp } from "utils/funcs";
import { serializeGraphData } from "utils/graph";
import { omit } from "utils/object";
import type { L7Runtime, LayerEntry } from "./runtime";
import { EMPTY, errorData, eventData } from "./utils";

const LAYERS = {
    point: PointLayer,
    line: LineLayer,
    polygon: PolygonLayer,
    heatmap: HeatmapLayer,
    raster: RasterLayer,
    image: ImageLayer,
    tileDebug: TileDebugLayer,
    geometry: GeometryLayer,
    canvas: CanvasLayer,
    cityBuilding: CityBuildingLayer,
};

function maskLayerIds(spec: L7Layer): string[] {
    return spec.options && "maskLayers" in spec.options ? (spec.options.maskLayers ?? []) : [];
}

function createLayer(spec: L7Layer, token: GlobalToken, locale: string): BaseLayer {
    const Constructor = LAYERS[spec.type];
    if (!Constructor) throw new Error(`Unsupported L7 layer: ${spec.type}`);
    const constructorOptions = resolveProp(omit(["maskLayers"], spec.options ?? EMPTY), { token, locale }) as Record<
        string,
        unknown
    >;
    if (spec.type === "canvas") constructorOptions.draw = resolveProp(spec.draw, { token, locale });
    const layer = new Constructor({ ...constructorOptions, name: spec.id });
    if ("source" in spec) {
        layer.source(
            serializeGraphData(spec.source.data),
            resolveProp(spec.source.options, { token, locale }) as Parameters<BaseLayer["source"]>[1]
        );
    }
    const encodedSpec = spec as L7EncodedLayer;
    for (const [field, config] of Object.entries(encodedSpec.scale ?? EMPTY)) {
        layer.scale(field, resolveProp(config, { token, locale }) as Parameters<BaseLayer["scale"]>[1]);
    }
    const resolvedShape = resolveProp(encodedSpec.shape, { token, locale });
    const textShape =
        resolvedShape === "text" || (resolvedShape as { values?: unknown } | undefined)?.values === "text";
    for (const name of ["shape", "color", "size", "rotate", "texture", "filter"] as const) {
        let value = name === "shape" ? resolvedShape : resolveProp(encodedSpec[name], { token, locale });
        if (value === undefined && name === "color" && !["raster", "image"].includes(spec.type)) {
            value = textShape ? token.colorText : token.colorPrimary;
        }
        if (value === undefined && name === "size" && textShape) value = token.fontSize;
        if (value === undefined) continue;
        if (value && typeof value === "object" && !Array.isArray(value) && "field" in value) {
            const mapping = value as { field: string; values?: Parameters<BaseLayer["color"]>[1] };
            layer[name](mapping.field, mapping.values);
        } else {
            layer[name](value as Parameters<BaseLayer["color"]>[0]);
        }
    }
    layer.style({
        fontFamily: token.fontFamily,
        ...(resolveProp("style" in spec ? (spec.style ?? EMPTY) : EMPTY, { token, locale }) as Record<string, unknown>),
    } as Parameters<BaseLayer["style"]>[0]);
    if (spec.type === "cityBuilding" && spec.light !== undefined) (layer as CityBuildingLayer).setLight(spec.light);
    if ("animate" in spec && spec.animate !== undefined)
        layer.animate(spec.animate as Parameters<BaseLayer["animate"]>[0]);
    if ("active" in spec)
        layer.active(
            spec.active === true
                ? { color: token.colorPrimaryHover }
                : ((spec.active ?? false) as Parameters<BaseLayer["active"]>[0])
        );
    if ("select" in spec)
        layer.select(
            spec.select === true
                ? { color: token.colorPrimaryActive }
                : ((spec.select ?? false) as Parameters<BaseLayer["select"]>[0])
        );
    if (spec.visible === false) {
        if (spec.type === "canvas") layer.once("inited", () => layer.hide());
        layer.hide();
    }
    return layer;
}

export function useLayers(
    runtime: L7Runtime,
    layers: L7Layer[],
    images: Record<string, string>,
    token: GlobalToken,
    locale: string,
    epoch: number
): number {
    const [layerEpoch, setLayerEpoch] = useState(0);
    const { scene: sceneRef, layers: entries, callbacks, version, pending, registeredImages } = runtime;

    const publishSelection = () => {
        callbacks.current.setProps?.({
            selectedData: Array.from(entries.current).flatMap(([layerId, { layer }]) => {
                const featureId = layer.getCurrentSelectedId();
                const feature = featureId == null ? undefined : layer.getSource().getFeatureById(featureId);
                return featureId == null || feature == null
                    ? []
                    : [{ layerId, featureId, feature: serializeGraphData(feature) }];
            }),
        });
    };

    useDeepCompareEffect(() => {
        const scene = sceneRef.current;
        if (!scene?.loaded) return;
        const revision = ++version.current;
        pending.current = pending.current.then(async () => {
            if (scene !== sceneRef.current || revision !== version.current) return;
            try {
                const ids = layers.map((spec) => spec.id);
                if (new Set(ids).size !== ids.length) throw new Error("L7 layer ids must be unique");
                scene.setBgColor(token.colorBgContainer);
                for (const name of Object.keys(registeredImages.current)) {
                    if (!(name in images) || registeredImages.current[name] !== images[name]) scene.removeImage(name);
                }
                for (const [name, url] of Object.entries(images)) {
                    if (registeredImages.current[name] !== url) await scene.addImage(name, url);
                    if (scene !== sceneRef.current || revision !== version.current) return;
                }
                registeredImages.current = { ...images };
                const appearance = JSON.stringify([
                    token.colorPrimary,
                    token.colorPrimaryHover,
                    token.colorPrimaryActive,
                    token.colorText,
                    token.fontFamily,
                    token.fontSize,
                    locale,
                    images,
                ]);
                const configuration = (value: L7Layer) =>
                    "source" in value ? { ...value, source: { options: value.source.options } } : value;
                const rebuild =
                    entries.current.size !== layers.length ||
                    layers.some((spec) => {
                        const entry = entries.current.get(spec.id);
                        return (
                            !entry ||
                            entry.appearance !== appearance ||
                            !isEqual(configuration(entry.spec), configuration(spec))
                        );
                    });
                if (!rebuild) {
                    for (const spec of layers) {
                        const entry = entries.current.get(spec.id);
                        if (!entry) continue;
                        if (
                            "source" in entry.spec &&
                            "source" in spec &&
                            !isEqual(entry.spec.source.data, spec.source.data)
                        ) {
                            entry.layer.setData(
                                serializeGraphData(spec.source.data),
                                resolveProp(spec.source.options, { token, locale }) as Parameters<
                                    BaseLayer["setData"]
                                >[1]
                            );
                            entry.spec = spec;
                        }
                    }
                } else {
                    for (const entry of entries.current.values()) {
                        await scene.removeLayer(entry.layer);
                        if (scene !== sceneRef.current || revision !== version.current) return;
                    }
                    entries.current.clear();
                    for (const spec of layers) {
                        for (const maskId of maskLayerIds(spec)) {
                            if (!ids.includes(maskId)) throw new Error(`Unknown L7 mask layer id: ${maskId}`);
                            if (maskId === spec.id) throw new Error(`L7 layer ${spec.id} cannot mask itself`);
                        }
                    }
                    const nextEntries = new Map<string, LayerEntry>();
                    for (const spec of layers) {
                        const layer = createLayer(spec, token, locale);
                        for (const name of ["click", "mouseenter"] as const) {
                            layer.on(name, (event: Record<string, unknown>) => {
                                if (scene !== sceneRef.current) return;
                                callbacks.current.setProps?.({
                                    [name === "click" ? "clickData" : "hoverData"]: eventData(spec.id, event),
                                });
                                if (name === "click")
                                    queueMicrotask(() => {
                                        if (scene === sceneRef.current) publishSelection();
                                    });
                            });
                        }
                        layer.on("mouseout", () => {
                            if (callbacks.current.clear_on_unhover) callbacks.current.setProps?.({ hoverData: null });
                        });
                        nextEntries.set(spec.id, { layer, spec, appearance });
                    }
                    for (const spec of layers) {
                        const entry = nextEntries.get(spec.id);
                        if (!entry) continue;
                        for (const maskId of maskLayerIds(spec)) {
                            const mask = nextEntries.get(maskId);
                            if (mask) entry.layer.addMask(mask.layer);
                        }
                    }
                    entries.current = nextEntries;
                    for (const { layer } of nextEntries.values()) scene.addLayer(layer);
                }
                publishSelection();
                scene.render();
                setLayerEpoch((value) => value + 1);
                callbacks.current.setProps?.({ errorData: null });
            } catch (reason) {
                if (scene === sceneRef.current) {
                    callbacks.current.setProps?.({ errorData: errorData(reason, "layers") });
                    console.error("L7 failed to update layers.", reason);
                }
            }
        });
    }, [layers, images, token, locale, epoch]);

    return layerEpoch;
}
