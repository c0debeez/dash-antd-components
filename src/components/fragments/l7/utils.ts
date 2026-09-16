import { Scene } from "@antv/l7-scene";
import type { IStatusOptions } from "@antv/l7-core";
import { Map as StandaloneMap } from "@antv/l7-maps/simple";
import type { L7ErrorData, L7EventData, L7Marker, L7Props, L7RelayoutData } from "props/extensions/L7";
import { serializeGraphData } from "utils/graph";

export const EMPTY = {};

type MapAdapter = NonNullable<L7Props["map"]>["type"];

export async function loadMapAdapter(type: MapAdapter) {
    switch (type) {
        case "MapLibre":
            return (await import(/* webpackChunkName: "async-l7-maplibre" */ "@antv/l7-maps/maplibre")).MapLibre;
        case "Leaflet":
            await import(/* webpackChunkName: "async-l7-leaflet" */ "leaflet/dist/leaflet.css");
            return (await import(/* webpackChunkName: "async-l7-leaflet" */ "./leaflet")).LeafletMap;
        case "Mapbox":
            return (await import(/* webpackChunkName: "async-l7-mapbox" */ "@antv/l7-maps/mapbox")).Mapbox;
        case "Gaode":
            return (await import(/* webpackChunkName: "async-l7-gaode" */ "@antv/l7-maps/gaode")).GaodeMap;
        case "Baidu":
            return (await import(/* webpackChunkName: "async-l7-baidu" */ "@antv/l7-maps/baidu")).BaiduMap;
        case "Tencent":
            return (await import(/* webpackChunkName: "async-l7-tencent" */ "@antv/l7-maps/tencent")).TencentMap;
        case "Tianditu":
            return (await import(/* webpackChunkName: "async-l7-tianditu" */ "@antv/l7-maps/tianditu")).TMap;
        case "Google":
            return (await import(/* webpackChunkName: "async-l7-google" */ "@antv/l7-maps/google")).GoogleMap;
        case "Earth":
            return (await import(/* webpackChunkName: "async-l7-earth" */ "@antv/l7-maps/earth")).Earth;
        default:
            return StandaloneMap;
    }
}

export function mapStatus(map: NonNullable<L7Props["map"]>): Partial<IStatusOptions> {
    const disabled = map.interactive === false;
    const status: Partial<IStatusOptions> = {
        doubleClickZoom: disabled ? false : map.doubleClickZoom,
        dragEnable: disabled ? false : typeof map.dragPan === "boolean" ? map.dragPan : undefined,
        rotateEnable: disabled ? false : map.rotateEnable,
        keyboardEnable: disabled ? false : map.keyboard,
        zoomEnable: disabled ? false : typeof map.scrollZoom === "boolean" ? map.scrollZoom : undefined,
    };
    return Object.fromEntries(Object.entries(status).filter(([, value]) => value !== undefined));
}

export function eventData(layerId: string, event: Record<string, unknown>): L7EventData {
    return serializeGraphData({
        targetType: "layer",
        layerId,
        featureId: event.featureId as number,
        feature: event.feature,
        event: String(event.type),
        lngLat: event.lngLat as L7EventData["lngLat"],
        point: { x: event.x as number, y: event.y as number },
        timestamp: Date.now(),
    });
}

export function markerEventData(spec: L7Marker, event: string, lngLat: { lng: number; lat: number }): L7EventData {
    return serializeGraphData({
        targetType: "marker",
        markerId: spec.id,
        data: spec.data,
        event,
        lngLat,
        timestamp: Date.now(),
    });
}

function readCameraValue(read: () => number, fallback = 0): number {
    try {
        const value = read();
        return Number.isFinite(value) ? value : fallback;
    } catch {
        return fallback;
    }
}

function readViewportSize(scene: Scene): [number, number] {
    try {
        const [width, height] = scene.getSize();
        if (Number.isFinite(width) && Number.isFinite(height)) return [width, height];
    } catch {
        // The Leaflet adapter inherits a getSize implementation that expects
        // a Mapbox-style transform object, which Leaflet does not expose.
    }

    const container = scene.getContainer();
    return [container?.clientWidth ?? 0, container?.clientHeight ?? 0];
}

export function viewportData(scene: Scene, event: L7RelayoutData["event"]): L7RelayoutData {
    const center = scene.getCenter();
    return serializeGraphData({
        event,
        center: [center.lng, center.lat],
        zoom: scene.getZoom(),
        // @antv/l7-leaflet inherits camera methods that call unsupported
        // Leaflet APIs. A Leaflet camera is always flat and north-aligned.
        pitch: readCameraValue(() => scene.getPitch()),
        rotation: readCameraValue(() => scene.getRotation()),
        bounds: scene.getBounds(),
        size: readViewportSize(scene),
        minZoom: scene.getMinZoom(),
        maxZoom: scene.getMaxZoom(),
        mapType: scene.getType(),
        timestamp: Date.now(),
    });
}

export function errorData(reason: unknown, phase: L7ErrorData["phase"]): L7ErrorData {
    const error = reason instanceof Error ? reason : new Error(`L7 ${phase} failed.`);
    return {
        phase,
        name: error.name,
        message: error.message,
        timestamp: Date.now(),
    };
}
