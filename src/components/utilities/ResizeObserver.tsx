import React, { useEffect, useRef } from "react";
import { ObservedSize, ResizeObserverProps } from "props/utilities/ResizeObserver";
import { getLoadingState, stringifyId } from "utils/dash3";
import { omit } from "utils/object";
import { watchObserverTargets } from "utils/observerTargets";

const measure = (entry: ResizeObserverEntry, box: ResizeObserverProps["box"]): ObservedSize => {
    if (box === "border-box") {
        const size = entry.borderBoxSize?.[0];
        if (!size) return entry.target.getBoundingClientRect();
        const vertical = /^(vertical|sideways)/.test(getComputedStyle(entry.target).writingMode);
        return vertical
            ? { width: size.blockSize, height: size.inlineSize }
            : { width: size.inlineSize, height: size.blockSize };
    }
    return entry.contentRect;
};

/** Observe an element's size in CSS pixels. */
const ResizeObserver = ({
    id,
    children,
    target,
    box = "content-box",
    disabled = false,
    debounce = 0,
    throttle = 100,
    precision = 0,
    n_resizes = 0,
    setProps,
    loading_state,
    ...domProps
}: ResizeObserverProps) => {
    const wrapper = useRef<HTMLDivElement>(null);
    const targetId = target == null ? undefined : stringifyId(target);
    const hasWrapper = targetId === undefined && children != null;
    const loading = getLoadingState(loading_state);
    const last = useRef<{ target: HTMLElement; size: ObservedSize }>();
    const current = useRef({ setProps, count: n_resizes, inputCount: n_resizes });
    if (current.current.inputCount !== n_resizes)
        current.current = { setProps, count: n_resizes, inputCount: n_resizes };
    current.current.setProps = setProps;

    useEffect(() => {
        if (disabled || typeof window.ResizeObserver === "undefined") return undefined;
        return watchObserverTargets(targetId, undefined, wrapper.current, (element) => {
            const factor = 10 ** Math.min(6, Math.max(0, Math.trunc(precision) || 0));
            const round = (value: number) => Math.round(value * factor) / factor;
            let active = true;
            let frame: number | undefined;
            let timeout: number | undefined;
            let pending: ObservedSize | undefined;
            let lastPublishedAt = -Infinity;

            const flush = () => {
                frame = undefined;
                if (!active || !pending) return;
                const size = pending;
                pending = undefined;
                const previous = last.current?.target === element ? last.current.size : undefined;
                if (previous?.width === size.width && previous.height === size.height) return;
                last.current = { target: element, size };
                lastPublishedAt = performance.now();
                if (previous) current.current.count += 1;
                current.current.setProps?.({ ...size, size, n_resizes: current.current.count });
            };
            const requestFlush = () => {
                timeout = undefined;
                frame = window.requestAnimationFrame(flush);
            };
            const observer = new window.ResizeObserver((entries) => {
                if (!active) return;
                const entry = entries[entries.length - 1];
                if (!entry) return;
                const size = measure(entry, box);
                pending = { width: round(size.width), height: round(size.height) };
                if (timeout !== undefined) window.clearTimeout(timeout);
                if (frame !== undefined) window.cancelAnimationFrame(frame);
                const wait = Math.max(debounce, lastPublishedAt + throttle - performance.now(), 0);
                if (wait > 0) timeout = window.setTimeout(requestFlush, wait);
                else requestFlush();
            });
            observer.observe(element, { box });
            return () => {
                active = false;
                observer.disconnect();
                if (frame !== undefined) window.cancelAnimationFrame(frame);
                if (timeout !== undefined) window.clearTimeout(timeout);
            };
        });
    }, [targetId, hasWrapper, box, disabled, debounce, throttle, precision]);

    return hasWrapper ? (
        <div
            {...omit(["width", "height", "size"], domProps)}
            id={id == null ? undefined : stringifyId(id)}
            ref={wrapper}
            data-dash-is-loading={loading || undefined}
        >
            {children}
        </div>
    ) : (
        <>{children}</>
    );
};

export default ResizeObserver;
