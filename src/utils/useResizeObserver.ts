import { type DependencyList, useEffect, useEffectEvent } from "react";

type ResizeTarget = Element | null | undefined;

/** Observe a lazily resolved element and coalesce notifications per animation frame. */
export const useResizeObserver = (
    resolveTarget: () => ResizeTarget,
    onResize: (entry: ResizeObserverEntry) => void,
    dependencies: DependencyList,
    enabled = true
) => {
    const handleResize = useEffectEvent(onResize);

    useEffect(() => {
        const target = resolveTarget();
        if (!enabled || !target || typeof ResizeObserver === "undefined") return undefined;

        let animationFrame: number | null = null;
        let latest: ResizeObserverEntry;
        const observer = new ResizeObserver(([entry]) => {
            if (!entry) return;
            latest = entry;
            if (animationFrame !== null) return;
            animationFrame = requestAnimationFrame(() => {
                animationFrame = null;
                handleResize(latest);
            });
        });
        observer.observe(target, { box: "border-box" });
        return () => {
            observer.disconnect();
            if (animationFrame !== null) cancelAnimationFrame(animationFrame);
        };
        // Callers pass the semantic signals that can change the resolved target.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [enabled, ...dependencies]);
};
