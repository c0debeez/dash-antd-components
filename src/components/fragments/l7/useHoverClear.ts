import { useEffect } from "react";
import type { L7Runtime } from "./runtime";

export function useHoverClear(runtime: L7Runtime, enabled: boolean): void {
    useEffect(() => {
        const root = runtime.root.current;
        if (!root || !enabled) return;

        const clearHover = () => runtime.callbacks.current.setProps?.({ hoverData: null });
        const enterControl = (event: PointerEvent) => {
            const target = event.target instanceof Element ? event.target.closest(".l7-control") : null;
            if (!target) return;
            const previous = event.relatedTarget instanceof Element ? event.relatedTarget.closest(".l7-control") : null;
            if (target !== previous) clearHover();
        };

        root.addEventListener("pointerover", enterControl);
        root.addEventListener("pointerleave", clearHover);
        return () => {
            root.removeEventListener("pointerover", enterControl);
            root.removeEventListener("pointerleave", clearHover);
        };
    }, [enabled, runtime]);
}
