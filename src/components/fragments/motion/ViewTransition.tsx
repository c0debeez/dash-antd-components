import React, { useLayoutEffect, useRef } from "react";
import type { ViewTransitionProps } from "props/extensions/ViewTransition";
import { renderDashSlot } from "utils/antd";
import { registerViewTransition, ViewOptions } from "utils/viewTransition";
import { useMotion } from "./useMotion";
import "./ViewTransition.css";

const ViewTransitionComponent = (props: ViewTransitionProps) => {
    const { animation = "fade", origin: center, reverse = false, ...common } = props;
    const { children, attributes, duration, easing, publish, complete, configurationError } = useMotion(common);
    const root = useRef<HTMLDivElement>(null);
    const origin = useRef<ViewOptions["origin"]>(undefined);
    useLayoutEffect(() => {
        if (configurationError) publish("error", configurationError);
        if (!props.id) return;
        let disposed = false;
        let transition: ViewTransition | undefined;
        let cancelled = false;
        let runningAnimation: Animation | undefined;
        const cancel = () => {
            cancelled = true;
            runningAnimation?.cancel();
            transition?.skipTransition();
        };
        const unregister = registerViewTransition(props.id, {
            cancel,
            run: async (update, options: ViewOptions = {}) => {
                cancelled = false;
                let updated = false;
                let updateError: unknown;
                let updateFailed = false;
                const apply = () => {
                    if (updated) return;
                    updated = true;
                    try {
                        update();
                    } catch (error) {
                        updateFailed = true;
                        updateError = error;
                        throw error;
                    }
                };
                if (configurationError || !document.startViewTransition || duration === 0) {
                    try {
                        apply();
                        if (!disposed && !configurationError) complete();
                    } catch (error) {
                        if (!disposed) publish("error", String(error));
                        throw error;
                    }
                    return;
                }
                const html = document.documentElement;
                const previous = html.getAttribute("data-dac-view-transition");
                const rect = root.current?.getBoundingClientRect();
                const point = options.origin ??
                    center ??
                    origin.current ?? {
                        x: rect ? rect.left + rect.width / 2 : innerWidth / 2,
                        y: rect ? rect.top + rect.height / 2 : innerHeight / 2,
                    };
                const x = Number.isFinite(point.x) ? Math.max(0, Math.min(innerWidth, point.x)) : innerWidth / 2;
                const y = Number.isFinite(point.y) ? Math.max(0, Math.min(innerHeight, point.y)) : innerHeight / 2;
                origin.current = undefined;
                html.setAttribute("data-dac-view-transition", (options.reverse ?? reverse) ? "reverse" : "forward");
                publish("running");
                try {
                    // Settle existing CSS transitions before either snapshot is captured.
                    void html.offsetWidth;
                    transition = document.startViewTransition(() => {
                        apply();
                        void html.offsetWidth;
                    });
                    // All three promises can reject when the update fails or the transition is skipped.
                    void transition.finished.catch(() => undefined);
                    void transition.updateCallbackDone.catch(() => undefined);
                    await transition.ready;
                    if (disposed || cancelled) {
                        transition.skipTransition();
                        return;
                    }
                    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
                    const clips = [`circle(0px at ${x}px ${y}px)`, `circle(${radius}px at ${x}px ${y}px)`];
                    const frames =
                        animation === "circular"
                            ? { clipPath: (options.reverse ?? reverse) ? [...clips].reverse() : clips }
                            : animation === "slide"
                              ? {
                                    transform:
                                        (options.reverse ?? reverse)
                                            ? ["translateX(0)", "translateX(100%)"]
                                            : ["translateX(100%)", "translateX(0)"],
                                }
                              : { opacity: (options.reverse ?? reverse) ? [1, 0] : [0, 1] };
                    runningAnimation = html.animate(frames, {
                        duration,
                        easing,
                        fill: "both",
                        pseudoElement:
                            (options.reverse ?? reverse)
                                ? "::view-transition-old(root)"
                                : "::view-transition-new(root)",
                    });
                    await runningAnimation.finished;
                    await transition.finished;
                    if (!disposed && !cancelled) complete();
                } catch {
                    // Unsupported snapshot/animation features must not prevent the application update.
                    try {
                        apply();
                    } catch (error) {
                        updateFailed = true;
                        updateError = error;
                    }
                    if (!disposed && updateFailed) publish("error", String(updateError));
                    else if (!disposed && !cancelled) complete();
                } finally {
                    runningAnimation?.cancel();
                    runningAnimation = undefined;
                    transition?.skipTransition();
                    if (transition) await transition.updateCallbackDone.catch(() => undefined);
                    transition = undefined;
                    void html.offsetWidth;
                    if (previous === null) html.removeAttribute("data-dac-view-transition");
                    else html.setAttribute("data-dac-view-transition", previous);
                    if (!disposed && cancelled) publish("idle");
                }
                if (updateFailed) throw updateError;
            },
        });
        return () => {
            disposed = true;
            unregister();
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [props.id, animation, duration, easing, center?.x, center?.y, reverse, configurationError]);

    return (
        <div
            {...attributes}
            ref={root}

            onClickCapture={(event) => {
                const rect = (event.target as Element).getBoundingClientRect();
                origin.current = event.detail
                    ? { x: event.clientX, y: event.clientY }
                    : { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
            }}
        >
            {renderDashSlot(children)}
        </div>
    );
};
export default ViewTransitionComponent;
