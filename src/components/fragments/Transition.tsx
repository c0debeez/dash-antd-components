import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { TransitionProps } from "props/extensions/Transition";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { registerViewTransition, ViewOptions } from "utils/viewTransition";
import "./Transition.css";

const Transition = (props: TransitionProps) => {
    const {
        children,
        mode = "presence",
        effect,
        visible = true,
        duration = 300,
        easing = "ease-in-out",
        appear = false,
        unmountOnExit = false,
        respectReducedMotion = true,
        status: _status,
        error: _error,
        n_complete = 0,
        loading_state,
        setProps,
        hidden,
        ...attributes
    } = props;
    void _status;
    void _error;
    const root = useRef<HTMLDivElement>(null);
    const content = useRef<HTMLDivElement>(null);
    const callbacks = useRef(setProps);
    const count = useRef(n_complete);
    useLayoutEffect(() => {
        callbacks.current = setProps;
        count.current = Math.max(count.current, n_complete);
    }, [setProps, n_complete]);
    const animation = useRef<Animation | null>(null);
    const first = useRef(true);
    const origin = useRef<{ x: number; y: number } | undefined>(undefined);
    const [exited, setExited] = useState(!visible);
    const selectedEffect = effect ?? "fade";
    const invalid =
        mode === "collapse"
            ? effect !== undefined
            : mode === "view"
              ? !["fade", "circular"].includes(selectedEffect)
              : !["fade", "slide", "scale"].includes(selectedEffect);
    const configurationError = invalid
        ? `Transition: effect '${effect}' is not supported in ${mode} mode.`
        : !Number.isFinite(duration) || duration < 0
          ? "Transition: duration must be a non-negative finite number."
          : !CSS.supports("animation-timing-function", easing)
            ? "Transition: invalid CSS easing."
            : null;
    const reduced = () => respectReducedMotion && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const publish = (state: NonNullable<TransitionProps["status"]>, error: string | null = null) => {
        callbacks.current?.({ status: state, error });
    };
    const complete = () => {
        count.current += 1;
        callbacks.current?.({ status: "finished", error: null, n_complete: count.current });
    };
    useEffect(() => {
        if (configurationError) publish("error", configurationError);
    }, [configurationError]);

    useLayoutEffect(() => {
        if (!root.current || !content.current) return;
        const node = root.current;
        const inner = content.current;
        if (mode === "view") {
            node.inert = false;
            node.hidden = Boolean(hidden);
            inner.style.height = "";
            inner.style.overflow = "";
            inner.style.opacity = "";
            inner.style.transform = "";
            animation.current = null;
            return;
        }
        const initial = first.current;
        first.current = false;
        let disposed = false;
        const old = getComputedStyle(inner);
        const from = { opacity: old.opacity, transform: old.transform };
        const oldHeight = inner.getBoundingClientRect().height;
        const interrupted = Boolean(animation.current);
        animation.current?.cancel();
        animation.current = null;
        node.hidden = false;
        node.inert = !visible;
        if (!visible && node.contains(document.activeElement)) {
            (document.activeElement as HTMLElement | null)?.blur();
        }
        const finish = (notify: boolean) => {
            if (disposed) return;
            animation.current?.cancel();
            animation.current = null;
            inner.style.height = "";
            inner.style.overflow = "";
            inner.style.opacity = "";
            inner.style.transform = "";
            setExited(!visible);
            node.hidden = !visible || Boolean(hidden);
            if (notify) complete();
        };
        if (configurationError || reduced() || !inner.animate || duration === 0 || (initial && (!appear || !visible))) {
            finish(!initial && !configurationError);
            return;
        }
        publish(visible ? "entering" : "exiting");
        const collapsed = {
            opacity: 0,
            transform:
                selectedEffect === "slide" ? "translateY(12px)" : selectedEffect === "scale" ? "scale(0.95)" : "none",
        };
        const expanded = { opacity: 1, transform: "none" };
        const animate = (frames: Keyframe[]) => {
            animation.current?.cancel();
            try {
                const next = inner.animate(frames, { duration, easing, fill: "both" });
                animation.current = next;
                next.finished
                    .then(() => {
                        if (animation.current === next) finish(true);
                    })
                    .catch(() => undefined);
            } catch (error) {
                finish(false);
                publish("error", String(error));
            }
        };
        let observer: ResizeObserver | undefined;
        if (mode === "collapse") {
            inner.style.overflow = "hidden";
            const target = inner.scrollHeight;
            animate([
                { height: `${interrupted ? oldHeight : visible ? 0 : oldHeight}px` },
                { height: `${visible ? target : 0}px` },
            ]);
            const child = inner.firstElementChild;
            if (visible && child) {
                let last = target;
                observer = new ResizeObserver(() => {
                    const height = child.getBoundingClientRect().height;
                    if (!disposed && animation.current && Math.abs(height - last) > 0.5) {
                        last = height;
                        animate([{ height: `${inner.getBoundingClientRect().height}px` }, { height: `${height}px` }]);
                    }
                });
                observer.observe(child);
            }
        } else animate([interrupted ? from : visible ? collapsed : expanded, visible ? expanded : collapsed]);
        return () => {
            disposed = true;
            observer?.disconnect();
            // Preserve the current frame for a reversing transition, then remove it on the next setup.
            try {
                animation.current?.commitStyles();
            } catch {
                /* An unmounted element has no computed style. */
            }
            animation.current?.cancel();
        };
        // setProps and completion output changes must not restart an animation.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [visible, mode, selectedEffect, duration, easing, appear, respectReducedMotion, configurationError, hidden]);

    useEffect(() => {
        if (mode !== "view" || !props.id) return;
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
                if (configurationError || reduced() || !document.startViewTransition || duration === 0) {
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
                    origin.current ?? {
                        x: rect ? rect.left + rect.width / 2 : innerWidth / 2,
                        y: rect ? rect.top + rect.height / 2 : innerHeight / 2,
                    };
                const x = Number.isFinite(point.x) ? Math.max(0, Math.min(innerWidth, point.x)) : innerWidth / 2;
                const y = Number.isFinite(point.y) ? Math.max(0, Math.min(innerHeight, point.y)) : innerHeight / 2;
                origin.current = undefined;
                html.setAttribute("data-dac-view-transition", options.reverse ? "reverse" : "forward");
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
                        selectedEffect === "circular"
                            ? { clipPath: options.reverse ? [...clips].reverse() : clips }
                            : { opacity: options.reverse ? [1, 0] : [0, 1] };
                    runningAnimation = html.animate(frames, {
                        duration,
                        easing,
                        fill: "both",
                        pseudoElement: options.reverse ? "::view-transition-old(root)" : "::view-transition-new(root)",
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
    }, [mode, props.id, selectedEffect, duration, easing, respectReducedMotion, configurationError]);

    return (
        <div
            {...attributes}
            ref={root}
            hidden={hidden || (mode !== "view" && !visible && exited)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            onClickCapture={(event) => {
                const rect = (event.target as Element).getBoundingClientRect();
                origin.current = event.detail
                    ? { x: event.clientX, y: event.clientY }
                    : { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
            }}
        >
            <div ref={content} style={{ display: "flow-root" }}>
                <div style={{ display: "flow-root" }}>
                    {(mode === "view" || visible || !exited || !unmountOnExit) && renderDashSlot(children)}
                </div>
            </div>
        </div>
    );
};

export default Transition;
