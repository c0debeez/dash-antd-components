import {
    ExportImage,
    Fullscreen,
    GeoLocate,
    LayerSwitch,
    Logo,
    MapTheme,
    MouseLocation,
    Scale,
    Swipe,
    Zoom,
} from "@antv/l7-component";
import type { IControl } from "@antv/l7-core";
import type { GlobalToken } from "antd/es/theme/interface";
import type { L7Control, L7Props } from "props/extensions/L7";
import { useDeepCompareEffect } from "ahooks";
import { resolveProp } from "utils/funcs";
import { omit } from "utils/object";
import type { L7Runtime } from "./runtime";
import { EMPTY, errorData } from "./utils";

export interface L7ControlText {
    zoomIn: string;
    zoomOut: string;
    fullscreen: string;
    exitFullscreen: string;
    geoLocate: string;
    exportImage: string;
    layerSwitch: string;
    mapTheme: string;
}

export function useControls(
    runtime: L7Runtime,
    controls: NonNullable<L7Props["controls"]>,
    text: L7ControlText,
    token: GlobalToken,
    locale: string,
    layerEpoch: number,
    epoch: number
): void {
    const { scene: sceneRef, layers: entries, callbacks } = runtime;

    useDeepCompareEffect(() => {
        const scene = sceneRef.current;
        if (!scene?.loaded) return;
        const instances: IControl[] = [];
        try {
            const normalized = controls.map((control) =>
                typeof control === "string" ? ({ type: control } as L7Control) : control
            );
            const unique = Array.from(
                new Map(normalized.map((control) => [control.id ?? control.type, control])).values()
            );
            const layerInstances = (ids: string[] = []) =>
                ids.flatMap((layerId) => {
                    const layer = entries.current.get(layerId)?.layer;
                    return layer ? [layer] : [];
                });
            for (const spec of unique) {
                const config = resolveProp(omit(["type", "id", "layers", "rightLayers"], spec), {
                    token,
                    locale,
                }) as Record<string, unknown>;
                let control: IControl;
                switch (spec.type) {
                    case "zoom":
                        control = new Zoom({
                            position: "bottomright",
                            zoomInTitle: text.zoomIn,
                            zoomOutTitle: text.zoomOut,
                            ...config,
                        });
                        break;
                    case "scale":
                        control = new Scale({ position: "bottomleft", ...config });
                        break;
                    case "logo":
                        control = new Logo(config);
                        break;
                    case "fullscreen":
                        control = new Fullscreen({
                            position: "topright",
                            title: text.fullscreen,
                            exitTitle: text.exitFullscreen,
                            ...config,
                        });
                        break;
                    case "geoLocate":
                        control = new GeoLocate({ title: text.geoLocate, ...config });
                        break;
                    case "exportImage": {
                        const imageType = spec.imageType ?? "png";
                        control = new ExportImage({
                            title: text.exportImage,
                            ...config,
                            imageType,
                            onExport: (dataUrl: string) =>
                                callbacks.current.setProps?.({
                                    exportData: {
                                        controlId: spec.id ?? "exportImage",
                                        imageType,
                                        dataUrl,
                                        timestamp: Date.now(),
                                    },
                                }),
                        });
                        break;
                    }
                    case "layerSwitch":
                        control = new LayerSwitch({
                            title: text.layerSwitch,
                            ...config,
                            ...(spec.layers
                                ? {
                                      layers: spec.layers.map((item) => {
                                          if (typeof item === "string") return item;
                                          const layer = entries.current.get(item.layer)?.layer;
                                          return layer ? { ...item, layer } : item.layer;
                                      }),
                                  }
                                : EMPTY),
                        });
                        break;
                    case "mouseLocation":
                        control = new MouseLocation(config);
                        break;
                    case "mapTheme":
                        control = new MapTheme({ title: text.mapTheme, ...config });
                        break;
                    case "swipe":
                        control = new Swipe({
                            ...config,
                            layers: layerInstances(spec.layers),
                            rightLayers: layerInstances(spec.rightLayers),
                        });
                        break;
                }
                scene.addControl(control);
                instances.push(control);
            }
            callbacks.current.setProps?.({ errorData: null });
        } catch (reason) {
            callbacks.current.setProps?.({ errorData: errorData(reason, "components") });
            console.error("L7 failed to update controls.", reason);
        }
        return () => {
            if (scene === sceneRef.current) instances.forEach((control) => scene.removeControl(control));
        };
    }, [controls, text, token, locale, layerEpoch, epoch]);
}
