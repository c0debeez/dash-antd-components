import React, { useEffect, useRef } from "react";
import ReactCountUp from "react-countup";
import type { RenderCounterProps } from "react-countup/build/types";
import { CountUpProps } from "props/extensions/Count";
import { getLoadingState } from "utils/dash3";

/** Animated number powered by react-countup. */
const CountUp = ({
    end,
    start = 0,
    duration = 2,
    delay,
    decimals = 0,
    decimal = ".",
    separator = ",",
    prefix = "",
    suffix = "",
    useEasing = true,
    useGrouping = true,
    useIndianSeparators = false,
    numerals,
    redraw = false,
    preserveValue,
    startOnMount = true,
    enableScrollSpy = true,
    scrollSpyDelay = 0,
    scrollSpyOnce = true,
    operation,
    updateValue,
    n_start,
    n_end,
    n_pause_resume,
    n_reset,
    n_update,
    id,
    setProps,
    loading_state,
    ...spanProps
}: CountUpProps) => {
    const controlsRef = useRef<RenderCounterProps | null>(null);
    // Upstream redraw restarts on every render, including echoes of our own counters.
    const animation = {
        end,
        start,
        duration,
        decimals,
        decimal,
        separator,
        prefix,
        suffix,
        useEasing,
        useGrouping,
        useIndianSeparators,
        numerals,
        preserveValue,
    };
    const animationKey = redraw ? JSON.stringify({ ...animation, delay }) : "stable";
    const countersRef = useRef({
        starts: n_start || 0,
        ends: n_end || 0,
        pauseResumes: n_pause_resume || 0,
        resets: n_reset || 0,
        updates: n_update || 0,
    });

    useEffect(() => {
        countersRef.current.starts = Math.max(countersRef.current.starts, n_start || 0);
        countersRef.current.ends = Math.max(countersRef.current.ends, n_end || 0);
        countersRef.current.pauseResumes = Math.max(countersRef.current.pauseResumes, n_pause_resume || 0);
        countersRef.current.resets = Math.max(countersRef.current.resets, n_reset || 0);
        countersRef.current.updates = Math.max(countersRef.current.updates, n_update || 0);
    }, [n_end, n_pause_resume, n_reset, n_start, n_update]);

    useEffect(() => {
        const controls = controlsRef.current;
        if (!controls) return;
        if (!enableScrollSpy || typeof IntersectionObserver === "undefined") {
            if (startOnMount) controls.start();
            return;
        }
        // Native scroll spy bypasses react-countup's onStart/onEnd callbacks.
        const node = controls.countUpRef.current;
        if (!node) return;
        let timer: ReturnType<typeof setTimeout> | undefined;
        let visible = false;
        const observer = new IntersectionObserver((entries) => {
            for (const entry of entries) {
                if (entry.isIntersecting === visible) continue;
                visible = entry.isIntersecting;
                if (visible) {
                    timer = setTimeout(() => {
                        if (scrollSpyOnce) observer.disconnect();
                        controls.start();
                    }, scrollSpyDelay);
                } else {
                    clearTimeout(timer);
                    controls.reset();
                }
            }
        });
        observer.observe(node);
        return () => {
            clearTimeout(timer);
            observer.disconnect();
        };
    }, [animationKey, enableScrollSpy, scrollSpyDelay, scrollSpyOnce, startOnMount]);

    useEffect(() => {
        if (!operation) return;
        const controls = controlsRef.current;
        if (!controls) return;
        if (operation === "start") {
            controls.start();
        } else if (operation === "pauseResume") {
            controls.pauseResume();
            countersRef.current.pauseResumes += 1;
            if (id) setProps?.({ n_pause_resume: countersRef.current.pauseResumes });
        } else if (operation === "reset") {
            controls.reset();
            countersRef.current.resets += 1;
            if (id) setProps?.({ n_reset: countersRef.current.resets });
        } else if (operation === "update") {
            controls.update(updateValue ?? end);
            countersRef.current.updates += 1;
            if (id) setProps?.({ n_update: countersRef.current.updates });
        }
        if (id) setProps?.({ operation: null });
    }, [end, id, operation, setProps, updateValue]);

    return (
        <ReactCountUp
            key={animationKey}
            {...animation}
            // A literal zero makes the render-prop component start independently.
            delay={delay === 0 ? undefined : delay}
            onStart={() => {
                countersRef.current.starts += 1;
                if (id) setProps?.({ n_start: countersRef.current.starts });
            }}
            onEnd={() => {
                countersRef.current.ends += 1;
                if (id) setProps?.({ n_end: countersRef.current.ends });
            }}
        >
            {(controls) => {
                controlsRef.current = controls;
                return (
                    <span
                        {...spanProps}
                        id={id}
                        ref={controls.countUpRef as React.RefObject<HTMLSpanElement>}
                        data-dash-is-loading={getLoadingState(loading_state) || undefined}
                    />
                );
            }}
        </ReactCountUp>
    );
};

export default CountUp;
