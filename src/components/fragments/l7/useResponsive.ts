import { useEffect } from "react";
import type { L7Runtime } from "./runtime";
import { viewportData } from "./utils";

export function useResponsive(runtime: L7Runtime, responsive: boolean, epoch: number): void {
    const { root, scene: sceneRef, callbacks } = runtime;

    useEffect(() => {
        if (!responsive || !root.current) return;
        const observer = new ResizeObserver(() => {
            const scene = sceneRef.current;
            if (!scene?.loaded) return;
            const nativeMap = scene.map as { resize?: () => void; checkResize?: () => void };
            nativeMap.resize?.();
            nativeMap.checkResize?.();
            scene.render();
            callbacks.current.setProps?.({ relayoutData: viewportData(scene, "resize") });
        });
        observer.observe(root.current);
        return () => observer.disconnect();
    }, [responsive, epoch, callbacks, root, sceneRef]);
}
