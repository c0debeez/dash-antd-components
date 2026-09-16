import type { L7Props } from "props/extensions/L7";
import { useDeepCompareEffect } from "ahooks";
import type { L7Runtime } from "./runtime";
import { errorData, viewportData } from "./utils";

export function useViewState(runtime: L7Runtime, viewState: L7Props["viewState"], epoch: number): void {
    const { scene: sceneRef, callbacks } = runtime;

    useDeepCompareEffect(() => {
        const scene = sceneRef.current;
        if (!scene?.loaded || !viewState) return;
        try {
            if (viewState.bounds) {
                scene.fitBounds(viewState.bounds, viewState.fitBoundsOptions);
            } else if (viewState.center && viewState.zoom !== undefined) {
                scene.setZoomAndCenter(viewState.zoom, viewState.center);
            } else {
                if (viewState.center) scene.setCenter(viewState.center);
                if (viewState.zoom !== undefined) scene.setZoom(viewState.zoom);
            }
            if (viewState.pitch !== undefined) scene.setPitch(viewState.pitch);
            if (viewState.rotation !== undefined) scene.setRotation(viewState.rotation);
            scene.render();
            callbacks.current.setProps?.({ relayoutData: viewportData(scene, "viewState"), errorData: null });
        } catch (reason) {
            callbacks.current.setProps?.({ errorData: errorData(reason, "scene") });
            console.error("L7 failed to update the viewport.", reason);
        }
    }, [viewState, epoch]);
}
