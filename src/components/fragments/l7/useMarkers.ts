import { Marker, MarkerLayer } from "@antv/l7-component";
import type { L7Marker, L7Props } from "props/extensions/L7";
import { useDeepCompareEffect } from "ahooks";
import { serializeGraphData } from "utils/graph";
import { omit } from "utils/object";
import type { L7Runtime } from "./runtime";
import { errorData, markerEventData } from "./utils";

export function useMarkers(
    runtime: L7Runtime,
    markers: L7Marker[],
    markerLayer: L7Props["markerLayer"],
    epoch: number
): void {
    const { scene: sceneRef, markers: markerEntries, markerLayer: markerLayerRef, callbacks } = runtime;

    useDeepCompareEffect(() => {
        const scene = sceneRef.current;
        if (!scene?.loaded) return;
        const previousLayer = markerLayerRef.current;
        if (previousLayer) scene.removeMarkerLayer(previousLayer);
        markerLayerRef.current = null;
        markerEntries.current.forEach(({ marker }) => marker.remove());
        markerEntries.current.clear();
        try {
            const ids = markers.map((spec) => spec.id);
            if (new Set(ids).size !== ids.length) throw new Error("L7 marker ids must be unique");
            const nativeLayer = new MarkerLayer(markerLayer);
            for (const spec of markers) {
                const marker = new Marker({
                    ...omit(["id", "lngLat", "data"], spec),
                    extData: serializeGraphData(spec.data),
                } as unknown as ConstructorParameters<typeof Marker>[0]).setLnglat({
                    lng: spec.lngLat[0],
                    lat: spec.lngLat[1],
                });
                for (const name of ["click", "mouseover"] as const) {
                    marker.on(name, (event: { lngLat?: { lng: number; lat: number } }) => {
                        if (scene !== sceneRef.current) return;
                        callbacks.current.setProps?.({
                            [name === "click" ? "clickData" : "hoverData"]: markerEventData(
                                spec,
                                name,
                                event.lngLat ?? { lng: spec.lngLat[0], lat: spec.lngLat[1] }
                            ),
                        });
                    });
                }
                marker.on("mouseout", () => {
                    if (callbacks.current.clear_on_unhover) callbacks.current.setProps?.({ hoverData: null });
                });
                marker.on("dragend", (lngLat: { lng: number; lat: number }) => {
                    if (scene !== sceneRef.current) return;
                    callbacks.current.setProps?.({
                        markers: callbacks.current.markers.map((value) =>
                            value.id === spec.id ? { ...value, lngLat: [lngLat.lng, lngLat.lat] } : value
                        ),
                    });
                });
                nativeLayer.addMarker(marker);
                markerEntries.current.set(spec.id, { marker, spec });
            }
            scene.addMarkerLayer(nativeLayer);
            markerLayerRef.current = nativeLayer;
            callbacks.current.setProps?.({ errorData: null });
        } catch (reason) {
            if (scene === sceneRef.current) {
                callbacks.current.setProps?.({ errorData: errorData(reason, "markers") });
                console.error("L7 failed to update markers.", reason);
            }
        }
        return () => {
            if (scene !== sceneRef.current || markerLayerRef.current === null) return;
            scene.removeMarkerLayer(markerLayerRef.current);
            markerLayerRef.current = null;
            markerEntries.current.clear();
        };
    }, [markers, markerLayer, epoch]);
}
