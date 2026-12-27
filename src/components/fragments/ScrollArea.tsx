import React, { useCallback, useEffect, useLayoutEffect, useRef } from "react";
import theme from "antd/es/theme";
import type { DashEventData } from "props/shared/events";
import type { ScrollAreaProps } from "props/utilities/ScrollArea";
import { getLoadingState, stringifyId } from "utils/dash3";
import { useDashEventPublisher } from "utils/dashEvents";
import "./ScrollArea.css";

const positive = (value: number, fallback = 0) => (Number.isFinite(value) ? Math.max(0, value) : fallback);
const edgeTolerance = 1;
const remainingY = (node: HTMLDivElement) => node.scrollHeight - node.clientHeight - node.scrollTop;

function anchorOf(node: HTMLDivElement, inner: HTMLDivElement) {
    const top = node.getBoundingClientRect().top + node.clientTop;
    for (const child of inner.children) {
        const rect = child.getBoundingClientRect();
        if (rect.height && rect.bottom > top && rect.top < top + node.clientHeight) {
            return { child, id: child.id, offset: rect.top - top };
        }
    }
}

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
        preserveScroll = false,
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
    const boundaries = useRef<{ atTop: boolean; atBottom: boolean }>(undefined);
    const followBottom = useRef(true);
    const anchor = useRef<ReturnType<typeof anchorOf>>(undefined);
    const pendingScroll = useRef<() => boolean>(undefined);
    const reconcile = useRef<() => void>(undefined);
    const publishedFollowing = useRef<boolean>(undefined);
    const canFollow = autoScroll && orientation !== "horizontal";
    const threshold = Math.max(edgeTolerance, positive(bottomThreshold));
    const thresholdRef = useRef(threshold);
    const counters = useRef({ top: n_top_reaches ?? 0, bottom: n_bottom_reaches ?? 0 });
    const publishedCounters = useRef({ top: n_top_reaches, bottom: n_bottom_reaches });
    const publish = useRef(setProps);
    useLayoutEffect(() => {
        thresholdRef.current = threshold;
        publish.current = setProps;
        if (publishedCounters.current.top !== n_top_reaches) {
            counters.current.top = n_top_reaches ?? 0;
            publishedCounters.current.top = n_top_reaches;
        }
        if (publishedCounters.current.bottom !== n_bottom_reaches) {
            counters.current.bottom = n_bottom_reaches ?? 0;
            publishedCounters.current.bottom = n_bottom_reaches;
        }
    }, [n_top_reaches, n_bottom_reaches, setProps, threshold]);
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
            const atTop = position.scrollTop <= Math.max(edgeTolerance, positive(topThreshold));
            const atBottom = remaining <= threshold;
            if (fromScroll) {
                followBottom.current = atBottom;
                if (preserveScroll && content.current) anchor.current = anchorOf(node, content.current);
            }
            const previous = boundaries.current;
            boundaries.current = { atTop, atBottom };

            const update: Partial<ScrollAreaProps> = {};
            const following = canFollow && followBottom.current;
            if (following !== publishedFollowing.current && (autoScroll || publishedFollowing.current !== undefined)) {
                publishedFollowing.current = update.following = following;
            }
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
        [autoScroll, canFollow, emit, preserveScroll, threshold, topThreshold]
    );

    const measureRef = useRef(measure);
    useLayoutEffect(() => {
        measureRef.current = measure;
    }, [measure]);
    useEffect(() => {
        const node = viewport.current;
        const inner = content.current;
        if (!node || !inner) return;
        let frame: number | null = null;
        const resize = () => {
            if (!node.clientHeight) return;
            if (pendingScroll.current?.()) {
                pendingScroll.current = undefined;
            } else if (canFollow && followBottom.current) {
                if (remainingY(node) >= edgeTolerance) node.scrollTop = node.scrollHeight - node.clientHeight;
            } else if (preserveScroll && anchor.current) {
                const { child, id: anchorId, offset } = anchor.current;
                const rendered = anchorId ? document.getElementById(anchorId) : child;
                if (rendered && inner.contains(rendered)) {
                    const next =
                        rendered.getBoundingClientRect().top - node.getBoundingClientRect().top - node.clientTop;
                    if (Math.abs(next - offset) >= edgeTolerance) node.scrollTop += next - offset;
                }
            }
            if (preserveScroll) anchor.current = anchorOf(node, inner);
            measureRef.current(false);
        };
        reconcile.current = resize;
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
            reconcile.current = undefined;
            observer?.disconnect();
            if (!observer) window.removeEventListener("resize", scheduleResize);
            if (frame !== null) cancelAnimationFrame(frame);
        };
    }, [canFollow, preserveScroll]);

    // Prepending and trimming in one patch can move the anchor without resizing content.
    useLayoutEffect(() => reconcile.current?.(), [children]);
    useEffect(() => measure(false), [measure]);

    const left = scrollTo?.left;
    const top = scrollTo?.top;
    const behavior = scrollTo?.behavior;
    const requestId = scrollTo?.requestId;
    const position = scrollTo?.position;
    const targetId = scrollTo?.target == null ? undefined : stringifyId(scrollTo.target);
    const align = scrollTo?.align ?? "nearest";
    useEffect(() => {
        if (left === undefined && top === undefined && !position && !targetId) {
            pendingScroll.current = undefined;
            return;
        }
        const apply = () => {
            const nextLeft = typeof left === "number" && Number.isFinite(left) ? left : undefined;
            let nextTop = typeof top === "number" && Number.isFinite(top) ? top : undefined;
            const node = viewport.current;
            const inner = content.current;
            if (!node || !inner || !node.clientWidth || !node.clientHeight) return false;
            const target = targetId ? document.getElementById(targetId) : null;
            if (target && inner.contains(target)) {
                const rect = target.getBoundingClientRect();
                const start = rect.top - node.getBoundingClientRect().top - node.clientTop;
                const end = start + rect.height - node.clientHeight;
                const offset =
                    align === "start"
                        ? start
                        : align === "end"
                          ? end
                          : align === "center"
                            ? (start + end) / 2
                            : start < 0 && end > 0
                              ? 0
                              : start < 0
                                ? start
                                : end > 0
                                  ? end
                                  : 0;
                nextTop = node.scrollTop + offset;
            } else if (nextTop === undefined && position) {
                nextTop = position === "bottom" ? node.scrollHeight : 0;
            }
            if (nextLeft === undefined && nextTop === undefined) return true;
            if (nextTop !== undefined) followBottom.current = false;
            const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
            const motion = reducedMotion ? "instant" : (behavior ?? (smooth ? "smooth" : "instant"));
            const previousY = node.scrollTop;
            node.scrollTo({
                left: nextLeft,
                top: nextTop,
                behavior: motion,
            });
            if (nextTop !== undefined && motion === "instant") {
                followBottom.current = remainingY(node) <= thresholdRef.current;
            }
            anchor.current = preserveScroll ? anchorOf(node, inner) : undefined;
            if (previousY === node.scrollTop) measureRef.current(false);
            return true;
        };
        pendingScroll.current = apply() ? undefined : apply;
    }, [align, behavior, left, position, preserveScroll, requestId, smooth, targetId, top]);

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
        overflowAnchor: preserveScroll ? "none" : undefined,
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
