import { LayerPopup, Popup } from "@antv/l7-component";
import type { GlobalToken } from "antd/es/theme/interface";
import type { L7Props } from "props/extensions/L7";
import { useDeepCompareEffect } from "ahooks";
import { resolveProp } from "utils/funcs";
import { omit } from "utils/object";
import type { L7Runtime } from "./runtime";
import { errorData } from "./utils";

export function usePopups(
    runtime: L7Runtime,
    popups: NonNullable<L7Props["popups"]>,
    token: GlobalToken,
    locale: string,
    layerEpoch: number,
    epoch: number
): void {
    const { scene: sceneRef, callbacks } = runtime;

    useDeepCompareEffect(() => {
        const scene = sceneRef.current;
        if (!scene?.loaded) return;
        const instances: Array<Popup | LayerPopup> = [];
        try {
            const ids = popups.map((spec) => spec.id);
            if (new Set(ids).size !== ids.length) throw new Error("L7 popup ids must be unique");
            for (const spec of popups) {
                if (spec.visible === false) continue;
                const config = resolveProp(omit(["id", "type", "visible", "lngLat"], spec), {
                    token,
                    locale,
                }) as Record<string, unknown>;
                if (spec.lngLat) config.lngLat = { lng: spec.lngLat[0], lat: spec.lngLat[1] };
                const popup =
                    spec.type === "layerPopup"
                        ? new LayerPopup(config as ConstructorParameters<typeof LayerPopup>[0])
                        : new Popup(config as ConstructorParameters<typeof Popup>[0]);
                scene.addPopup(popup);
                instances.push(popup);
            }
            callbacks.current.setProps?.({ errorData: null });
        } catch (reason) {
            callbacks.current.setProps?.({ errorData: errorData(reason, "components") });
            console.error("L7 failed to update popups.", reason);
        }
        return () => {
            if (scene === sceneRef.current) instances.forEach((popup) => scene.removePopup(popup));
        };
    }, [popups, token, locale, layerEpoch, epoch]);
}
