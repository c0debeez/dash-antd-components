import { useState } from "react";
import { Scene } from "@antv/l7-scene";
import type { ISceneConfig } from "@antv/l7-core";
import type { L7Props } from "props/extensions/L7";
import { useDeepCompareEffect } from "ahooks";
import { omit } from "utils/object";
import { loadTianditu } from "utils/tianditu";
import type { L7Runtime } from "./runtime";
import { EMPTY, errorData, loadMapAdapter, mapStatus, viewportData } from "./utils";

export function useScene(
    runtime: L7Runtime,
    map: NonNullable<L7Props["map"]>,
    options: NonNullable<L7Props["options"]>
): number {
    const [epoch, setEpoch] = useState(0);
    const { root, scene: sceneRef, layers, markers, markerLayer, callbacks, version, registeredImages } = runtime;

    useDeepCompareEffect(() => {
        let scene: Scene | undefined;
        let alive = true;
        layers.current = new Map();
        markers.current = new Map();
        markerLayer.current = null;
        registeredImages.current = {};
        callbacks.current.setProps?.({ errorData: null });
        const initialize = async () => {
            try {
                const probe = document.createElement("canvas");
                const context = probe.getContext("webgl2") ?? probe.getContext("webgl");
                if (!context) {
                    if (alive)
                        callbacks.current.setProps?.({
                            errorData: errorData(new Error("WebGL is unavailable."), "initialize"),
                        });
                    return;
                }
                context.getExtension("WEBGL_lose_context")?.loseContext();
                const Constructor = await loadMapAdapter(map.type ?? "Map");
                if (!alive) return;
                if (map.type === "Tianditu") await loadTianditu(map.token ?? map.options?.token);
                if (!alive || !root.current) return;
                const nativeMap = new Constructor({
                    ...omit(["id", "container", "mapInstance"], map.options ?? EMPTY),
                    ...omit(["type", "options", "id", "container", "mapInstance"], map),
                    ...(map.plugin ? { plugin: [...map.plugin] } : EMPTY),
                    ...(map.libraries ? { libraries: [...map.libraries] } : EMPTY),
                    ...(map.type === "Mapbox" && map.accessToken && !map.token ? { token: map.accessToken } : EMPTY),
                });
                scene = new Scene({
                    ...omit(["id", "map", "canvas", "gl", "passes"], options),
                    id: root.current,
                    map: nativeMap,
                } as ISceneConfig);
                sceneRef.current = scene;
                const loaded = () => {
                    if (alive && scene) {
                        scene.setMapStatus(mapStatus(map));
                        callbacks.current.setProps?.({ relayoutData: viewportData(scene, "loaded") });
                        setEpoch((value) => value + 1);
                    }
                };
                scene.on("loaded", loaded);
                scene.on("error", (reason: unknown) => {
                    if (alive) callbacks.current.setProps?.({ errorData: errorData(reason, "scene") });
                });
                scene.on("moveend", () => {
                    if (!alive || !scene) return;
                    callbacks.current.setProps?.({ relayoutData: viewportData(scene, "moveend") });
                });
                if (scene.loaded) loaded();
            } catch (reason) {
                if (alive) {
                    callbacks.current.setProps?.({ errorData: errorData(reason, "initialize") });
                    console.error("L7 failed to initialize.", reason);
                }
            }
        };
        void initialize();
        return () => {
            alive = false;
            version.current += 1;
            sceneRef.current = null;
            scene?.destroy();
        };
    }, [map, options]);

    return epoch;
}
