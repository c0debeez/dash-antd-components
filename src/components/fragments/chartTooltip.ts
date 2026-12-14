type Boundary = "viewport" | "container";
type Edges = { left: number; top: number; right: number; bottom: number };

export function usesNativeTooltipBounds(spec: unknown): boolean {
    if (!spec || typeof spec !== "object") return false;
    const { interaction, children } = spec as {
        interaction?: Record<string, { mount?: unknown; bounding?: unknown } | boolean>;
        children?: unknown[];
    };
    return (
        Object.values(interaction ?? {}).some(
            (options) => options && typeof options === "object" && (options.mount != null || options.bounding != null)
        ) ||
        (Array.isArray(children) && children.some(usesNativeTooltipBounds))
    );
}

export function tooltipOffset(rect: Edges, bounds: Edges) {
    const x = Math.max(bounds.left, Math.min(rect.left, bounds.right - (rect.right - rect.left))) - rect.left;
    const y = Math.max(bounds.top, Math.min(rect.top, bounds.bottom - (rect.bottom - rect.top))) - rect.top;
    return { x, y };
}

function intersect(bounds: Edges, rect: Edges, horizontal = true, vertical = true) {
    if (horizontal) {
        bounds.left = Math.max(bounds.left, rect.left);
        bounds.right = Math.min(bounds.right, rect.right);
    }
    if (vertical) {
        bounds.top = Math.max(bounds.top, rect.top);
        bounds.bottom = Math.min(bounds.bottom, rect.bottom);
    }
}

export function observeChartTooltip(
    root: HTMLElement,
    boundary: Boundary,
    padding: number,
    usesNativeBounds: () => boolean
) {
    const document = root.ownerDocument;
    const view = document.defaultView;
    if (!view) return null;
    const gap = Number.isFinite(padding) ? Math.max(0, padding) : 8;
    const chartRoot = root.closest("[data-dac-chart]");
    const placement = new WeakMap<HTMLElement, { x: number; y: number; maxWidth: string; maxHeight: string }>();
    let frame: number | undefined;
    let hasTooltip = false;

    const fit = () => {
        frame = undefined;
        if (!root.isConnected || usesNativeBounds()) return;
        const chartRect = root.getBoundingClientRect();
        if (!chartRect.width || !chartRect.height) return;

        const viewport = view.visualViewport;
        const left = viewport?.offsetLeft ?? 0;
        const top = viewport?.offsetTop ?? 0;
        const bounds = {
            left,
            top,
            right: left + (viewport?.width ?? document.documentElement.clientWidth),
            bottom: top + (viewport?.height ?? document.documentElement.clientHeight),
        };
        if (boundary === "container") intersect(bounds, chartRect);
        for (
            let ancestor: HTMLElement | null = root;
            ancestor && ancestor !== document.body;
            ancestor = ancestor.parentElement
        ) {
            const { overflowX, overflowY } = view.getComputedStyle(ancestor);
            if (overflowX === "visible" && overflowY === "visible") continue;
            const rect = ancestor.getBoundingClientRect();
            const x = rect.left + ancestor.clientLeft;
            const y = rect.top + ancestor.clientTop;
            intersect(
                bounds,
                { left: x, top: y, right: x + ancestor.clientWidth, bottom: y + ancestor.clientHeight },
                overflowX !== "visible",
                overflowY !== "visible"
            );
        }

        const width = bounds.right - bounds.left;
        const height = bounds.bottom - bounds.top;
        if (width <= 0 || height <= 0) return;
        const insetX = Math.min(gap, Math.max(0, (width - 1) / 2));
        const insetY = Math.min(gap, Math.max(0, (height - 1) / 2));
        bounds.left += insetX;
        bounds.right -= insetX;
        bounds.top += insetY;
        bounds.bottom -= insetY;

        root.querySelectorAll<HTMLElement>(".g2-tooltip").forEach((tooltip) => {
            if (
                tooltip.closest("[data-dac-chart]") !== chartRoot ||
                view.getComputedStyle(tooltip).visibility === "hidden"
            )
                return;
            // Keep G2's visibility transition, but do not animate through a clipped position.
            const previous = placement.get(tooltip) ?? {
                x: 0,
                y: 0,
                maxWidth: tooltip.style.maxWidth || "none",
                maxHeight: tooltip.style.maxHeight || "none",
            };
            const limit = (original: string, pixels: number) =>
                original === "none" ? `${pixels}px` : `min(${original}, ${pixels}px)`;
            tooltip.style.transitionProperty = "visibility";
            tooltip.style.boxSizing = "border-box";
            tooltip.style.minWidth = "0";
            tooltip.style.maxWidth = limit(previous.maxWidth, width - insetX * 2);
            tooltip.style.maxHeight = limit(previous.maxHeight, height - insetY * 2);
            tooltip.style.overflow = "auto";
            const rect = tooltip.getBoundingClientRect();
            if (!rect.width || !rect.height) return;
            const next = tooltipOffset(
                {
                    left: rect.left - previous.x,
                    right: rect.right - previous.x,
                    top: rect.top - previous.y,
                    bottom: rect.bottom - previous.y,
                },
                bounds
            );
            placement.set(tooltip, { ...previous, ...next });
            tooltip.style.translate = `${next.x}px ${next.y}px`;
        });
    };

    const onViewportChange = () => {
        if (hasTooltip && frame === undefined) frame = view.requestAnimationFrame(fit);
    };
    view.addEventListener("scroll", onViewportChange, { capture: true, passive: true });
    view.addEventListener("resize", onViewportChange);
    view.visualViewport?.addEventListener("resize", onViewportChange);
    view.visualViewport?.addEventListener("scroll", onViewportChange);
    return {
        schedule: () => {
            hasTooltip = true;
            onViewportChange();
        },
        hide: () => {
            hasTooltip = false;
        },
        disconnect: () => {
            if (frame !== undefined) view.cancelAnimationFrame(frame);
            view.removeEventListener("scroll", onViewportChange, true);
            view.removeEventListener("resize", onViewportChange);
            view.visualViewport?.removeEventListener("resize", onViewportChange);
            view.visualViewport?.removeEventListener("scroll", onViewportChange);
        },
    };
}
