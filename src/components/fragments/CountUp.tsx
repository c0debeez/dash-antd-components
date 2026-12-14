import React, { useEffect, useRef } from "react";
import ReactCountUp from "react-countup";
import type { CountUpApi } from "react-countup/build/types";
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
    const controlsRef = useRef<CountUpApi | null>(null);
    const hasAutoStartedRef = useRef(false);
    const countUpDelay = !startOnMount && delay === 0 ? undefined : delay;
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
        return () => controls?.getCountUp().unobserve();
    }, []);

    useEffect(() => {
        // react-countup leaves render-prop instances idle unless delay is exactly zero.
        if (enableScrollSpy || !startOnMount || delay === 0 || hasAutoStartedRef.current) return;
        hasAutoStartedRef.current = true;
        controlsRef.current?.start();
    }, [delay, enableScrollSpy, startOnMount]);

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
            end={end}
            start={start}
            duration={duration}
            delay={countUpDelay}
            decimals={decimals}
            decimal={decimal}
            separator={separator}
            prefix={prefix}
            suffix={suffix}
            useEasing={useEasing}
            useGrouping={useGrouping}
            useIndianSeparators={useIndianSeparators}
            numerals={numerals}
            redraw={redraw}
            preserveValue={preserveValue}
            startOnMount={startOnMount}
            enableScrollSpy={enableScrollSpy}
            scrollSpyDelay={scrollSpyDelay}
            scrollSpyOnce={scrollSpyOnce}
            onStart={() => {
                countersRef.current.starts += 1;
                if (id) setProps?.({ n_start: countersRef.current.starts });
            }}
            onEnd={() => {
                countersRef.current.ends += 1;
                if (id) setProps?.({ n_end: countersRef.current.ends });
            }}
        >
            {({ countUpRef, ...controls }) => {
                controlsRef.current = controls;
                return (
                    <span
                        {...spanProps}
                        id={id}
                        ref={countUpRef as React.RefObject<HTMLSpanElement>}
                        data-dash-is-loading={getLoadingState(loading_state) || undefined}
                    />
                );
            }}
        </ReactCountUp>
    );
};

export default CountUp;
