import React, { useLayoutEffect, useState, useRef } from "react";
import type { MotionProps } from "props/extensions/Motion";
import { renderDashSlot } from "utils/antd";
import { frame, boundary, expanded } from "./presets";
import { useMotion } from "./useMotion";

export default function Motion(props: MotionProps) {
    const {
        animation = "fade",
        replay = 0,
        initial,
        enter = animation,
        exit = animation,
        animate,
        visible = true,
        keepMounted = true,
        appear = true,
        delay = 0,
        viewport,
        whileHover,
        whileTap,
        whileFocus,
        ...common
    } = props;
    const {
        children,
        attributes,
        duration,
        exitDuration,
        tapDuration,
        easing,
        exitEasing,
        configurationError,
        publish,
        complete,
    } = useMotion(common);
    const root = useRef<HTMLDivElement>(null);
    const content = useRef<HTMLDivElement>(null);
    const [entered, setEntered] = useState(false);
    const [exited, setExited] = useState(!visible);
    const [hover, setHover] = useState(false);
    const [focus, setFocus] = useState(false);
    const [tap, setTap] = useState(false);
    const once = viewport?.once ?? true;
    const threshold = Math.max(0, Math.min(1, viewport?.threshold ?? 0));
    const observe = !!viewport;
    useLayoutEffect(() => {
        if (!observe || !root.current) return;
        if (!window.IntersectionObserver) {
            setEntered(true);
            return;
        }
        const observer = new IntersectionObserver(
            ([entry]) => {
                const inside = entry.isIntersecting && entry.intersectionRatio >= threshold;
                setEntered(inside);
                if (inside && once) observer.disconnect();
            },
            { threshold }
        );
        observer.observe(root.current);
        return () => observer.disconnect();
    }, [observe, once, threshold]);
    const shown = visible && (!observe || entered);
    const target = { ...animate, ...(hover && whileHover), ...(focus && whileFocus), ...(tap && whileTap) };
    const previous = useRef<boolean | undefined>(undefined);
    const interrupted = useRef<Keyframe | undefined>(undefined);
    const first = useRef(true);
    const lastReplay = useRef(replay);
    const signal = JSON.stringify([target, enter, exit, initial]);
    useLayoutEffect(() => {
        const element = content.current;
        if (!element) return;
        const was = previous.current;
        const restarting = shown && lastReplay.current !== replay;
        lastReplay.current = replay;
        const entering = shown && (was !== true || restarting);
        const start = (first.current || restarting) && initial ? initial : enter;
        const spec = shown ? start : exit;
        const from = restarting ? undefined : interrupted.current;
        interrupted.current = undefined;
        previous.current = shown;
        if (shown) {
            setExited(false);
            first.current = false;
        } else {
            setHover(false);
            setFocus(false);
            setTap(false);
        }
        const settle = () => {
            Object.assign(element.style, frame(target));
            element.style.visibility = shown ? "" : "hidden";
            setExited(!shown);
        };
        if (configurationError) {
            settle();
            publish("error", configurationError);
            return;
        }
        if ((!shown && !was && !from) || (was === undefined && !appear && !observe)) {
            settle();
            return;
        }
        element.style.visibility = "";
        let active: Animation | undefined;
        let cancelled = false;
        try {
            const edge = boundary(spec);
            const full = expanded(spec, element, target);
            const current = getComputedStyle(element);
            const origin =
                from ??
                (entering
                    ? edge
                    : shown
                      ? { opacity: current.opacity, transform: current.transform, filter: current.filter }
                      : full);
            const ms = shown ? (entering ? duration : tap ? tapDuration : exitDuration) : exitDuration;
            if (!ms || spec === "none" || !element.animate) {
                settle();
                queueMicrotask(() => {
                    if (!cancelled) complete();
                });
            } else {
                active = element.animate([origin, shown ? full : edge], {
                    duration: ms,
                    delay: was === shown && !restarting ? 0 : Math.max(0, delay),
                    easing: shown ? easing : exitEasing,
                    fill: "both",
                });
                publish(entering ? "entering" : shown ? "running" : "exiting");
                active.onfinish = () => {
                    if (cancelled) return;
                    settle();
                    active?.cancel();
                    active = undefined;
                    complete();
                };
            }
        } catch (error) {
            settle();
            publish("error", String(error));
        }
        return () => {
            cancelled = true;
            if (active) {
                const css = getComputedStyle(element);
                interrupted.current = {
                    opacity: css.opacity,
                    transform: css.transform,
                    filter: css.filter,
                    ...(spec === "collapse" && { height: css.height, overflow: "clip" }),
                    ...(spec === "collapseWidth" && { width: css.width, overflow: "clip" }),
                };
                active.cancel();
            }
        };
        // The serialized frames avoid restarting on Dash echoes of status and n_complete.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [
        shown,
        replay,
        signal,
        appear,
        delay,
        duration,
        exitDuration,
        tapDuration,
        easing,
        exitEasing,
        configurationError,
        publish,
        complete,
    ]);
    return (
        <div
            {...attributes}
            ref={root}
            hidden={attributes.hidden || (!visible && exited)}
            onPointerEnter={() => whileHover && setHover(true)}
            onPointerLeave={() => {
                setHover(false);
                setTap(false);
            }}
            onPointerDown={() => whileTap && setTap(true)}
            onPointerUp={() => setTap(false)}
            onPointerCancel={() => setTap(false)}
            onFocus={() => whileFocus && setFocus(true)}
            onBlur={(event) => {
                if (!event.currentTarget.contains(event.relatedTarget)) setFocus(false);
            }}
        >
            <div ref={content} style={{ display: "flow-root" }}>
                {(keepMounted || visible || !exited) && renderDashSlot(children)}
            </div>
        </div>
    );
}
