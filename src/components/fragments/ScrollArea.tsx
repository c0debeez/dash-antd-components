import React, { useCallback, useEffect, useRef } from "react";
import { theme } from "antd";
import type { DashEventData } from "props/shared/events";
import type { ScrollAreaProps } from "props/utilities/ScrollArea";
import { getLoadingState, stringifyId } from "utils/dash3";
import { useDashEventPublisher } from "utils/dashEvents";
import "./ScrollArea.css";

const positive = (value: number, fallback = 0) => (Number.isFinite(value) ? Math.max(0, value) : fallback);
const edgeTolerance = 1;

const positionOf = (node: HTMLDivElement) => ({
    scrollLeft: node.scrollLeft,
    scrollTop: node.scrollTop,
    scrollWidth: node.scrollWidth,
    scrollHeight: node.scrollHeight,
    clientWidth: node.clientWidth,
    clientHeight: node.clientHeight,
});

/** ScrollArea */
const ScrollArea = (props: ScrollAreaProps) => {
    const {
        id,
        children,
        className,
        style,
        role,
        dir,
        lang,
        hidden,
        tabIndex = 0,
        loading_state,
        orientation = "vertical",
        scrollbar = "auto",
        scrollbarSize = 6,
        smooth = false,
        topThreshold = 0,
        bottomThreshold = 0,
        autoScroll = false,
        scrollTo,
        classNames,
        styles,
        n_top_reaches,
        n_bottom_reaches,
        events,
        setProps,
    } = props;
    const { token } = theme.useToken();
    const isLoading = getLoadingState(loading_state);
    const viewport = useRef<HTMLDivElement>(null);
    const content = useRef<HTMLDivElement>(null);
    const boundaries = useRef<{ atTop: boolean; atBottom: boolean }>();
    const followBottom = useRef(true);
    const counters = useRef({ top: n_top_reaches ?? 0, bottom: n_bottom_reaches ?? 0 });
    const publishedCounters = useRef({ top: n_top_reaches, bottom: n_bottom_reaches });
    if (publishedCounters.current.top !== n_top_reaches) {
        counters.current.top = n_top_reaches ?? 0;
        publishedCounters.current.top = n_top_reaches;
    }
    if (publishedCounters.current.bottom !== n_bottom_reaches) {
        counters.current.bottom = n_bottom_reaches ?? 0;
        publishedCounters.current.bottom = n_bottom_reaches;
    }

    const publish = useRef(setProps);
    publish.current = setProps;
    const publishEvent = useCallback((update: Record<string, unknown>) => {
        if ((update.eventData as DashEventData).name !== "scroll") {
            publish.current?.(update);
            return;
        }
        const { position, progress } = (update.eventData as DashEventData).detail as {
            position: ReturnType<typeof positionOf>;
            progress: number;
        };
        publish.current?.({ ...update, scrollPosition: position, scrollProgress: progress });
    }, []);
    const { emit, emitLazy } = useDashEventPublisher("scroll-area", events, publishEvent);

    const measure = useCallback(
        (fromScroll: boolean) => {
            const node = viewport.current;
            if (!node || (!node.clientWidth && !node.clientHeight)) return;
            const position = positionOf(node);
            const remaining = position.scrollHeight - position.clientHeight - position.scrollTop;
            followBottom.current = remaining <= edgeTolerance;
            const atTop = position.scrollTop <= Math.max(edgeTolerance, positive(topThreshold));
            const atBottom = remaining <= Math.max(edgeTolerance, positive(bottomThreshold));
            const previous = boundaries.current;
            boundaries.current = { atTop, atBottom };

            const update: Partial<ScrollAreaProps> = {};
            if (atTop !== previous?.atTop) update.atTop = atTop;
            if (atBottom !== previous?.atBottom) update.atBottom = atBottom;
            const reachedTop = fromScroll && previous?.atTop === false && atTop;
            const reachedBottom = fromScroll && previous?.atBottom === false && atBottom;
            if (reachedTop) update.n_top_reaches = ++counters.current.top;
            if (reachedBottom) update.n_bottom_reaches = ++counters.current.bottom;
            if (Object.keys(update).length) publish.current?.(update);
            if (reachedTop) emit("topReach", "viewport", position);
            if (reachedBottom) emit("bottomReach", "viewport", position);
        },
        [bottomThreshold, emit, topThreshold]
    );

    const measureRef = useRef(measure);
    measureRef.current = measure;
    useEffect(() => {
        const node = viewport.current;
        const inner = content.current;
        if (!node || !inner) return;
        let frame: number | null = null;
        const resize = () => {
            if (autoScroll && orientation !== "horizontal" && followBottom.current && node.clientHeight) {
                const bottom = node.scrollHeight - node.clientHeight;
                if (Math.abs(node.scrollTop - bottom) >= edgeTolerance) node.scrollTop = bottom;
            }
            measureRef.current(false);
        };
        const scheduleResize = () => {
            if (frame !== null) return;
            frame = requestAnimationFrame(() => {
                frame = null;
                resize();
            });
        };
        resize();
        const observer = typeof ResizeObserver === "undefined" ? undefined : new ResizeObserver(scheduleResize);
        observer?.observe(node);
        observer?.observe(inner);
        if (!observer) window.addEventListener("resize", scheduleResize);
        return () => {
            observer?.disconnect();
            if (!observer) window.removeEventListener("resize", scheduleResize);
            if (frame !== null) cancelAnimationFrame(frame);
        };
    }, [autoScroll, orientation]);

    useEffect(() => measure(false), [measure]);

    const left = scrollTo?.left;
    const top = scrollTo?.top;
    const behavior = scrollTo?.behavior;
    const requestId = scrollTo?.requestId;
    useEffect(() => {
        const nextLeft = typeof left === "number" && Number.isFinite(left) ? left : undefined;
        const nextTop = typeof top === "number" && Number.isFinite(top) ? top : undefined;
        const node = viewport.current;
        if (!node || (nextLeft === undefined && nextTop === undefined)) return;
        if (nextTop !== undefined) followBottom.current = false;
        const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
        const motion = reducedMotion ? "instant" : (behavior ?? (smooth ? "smooth" : "instant"));
        node.scrollTo({
            left: nextLeft,
            top: nextTop,
            behavior: motion,
        });
        if (nextTop !== undefined && motion === "instant") {
            followBottom.current = node.scrollHeight - node.clientHeight - node.scrollTop <= edgeTolerance;
        }
    }, [behavior, left, requestId, smooth, top]);

    const onScroll = () => {
        measure(true);
        emitLazy("scroll", "viewport", () => {
            const node = viewport.current;
            if (!node) return;
            const position = positionOf(node);
            const horizontal = orientation === "horizontal";
            const maximum = horizontal
                ? position.scrollWidth - position.clientWidth
                : position.scrollHeight - position.clientHeight;
            const offset = horizontal ? Math.abs(position.scrollLeft) : position.scrollTop;
            const progress = maximum > 0 ? Math.min(1, Math.max(0, offset / maximum)) : 0;
            return { position, progress };
        });
    };

    const attributes = Object.fromEntries(
        Object.entries(props).filter(([key]) => key.startsWith("data-") || key.startsWith("aria-"))
    );
    const rootStyle = {
        "--dac-scrollbar-size": `${positive(scrollbarSize, 6)}px`,
        "--dac-scrollbar-thumb": token.colorTextQuaternary,
        "--dac-scrollbar-hover": token.colorTextTertiary,
        "--dac-scrollbar-active": token.colorTextSecondary,
        "--dac-scrollbar-radius": `${token.borderRadiusLG}px`,
        ...styles?.root,
        ...style,
    } as React.CSSProperties;

    return (
        <div
            ref={viewport}
            id={id == null ? undefined : stringifyId(id)}
            {...attributes}
            className={["dac-scroll-area", classNames?.root, className].filter(Boolean).join(" ")}
            style={rootStyle}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            tabIndex={tabIndex}
            data-dash-is-loading={isLoading || undefined}
            data-dac-orientation={orientation}
            data-dac-scrollbar={scrollbar}
            onScroll={onScroll}
        >
            <div
                ref={content}
                className={["dac-scroll-area-content", classNames?.content].filter(Boolean).join(" ")}
                style={styles?.content}
            >
                {children}
            </div>
        </div>
    );
};

export default ScrollArea;
