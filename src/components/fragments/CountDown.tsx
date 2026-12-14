import React, { useEffect, useRef } from "react";
import ReactCountdown, { CountdownRenderProps, CountdownTimeDelta } from "react-countdown";
import { CountDownProps, CountDownStatus } from "props/extensions/Count";
import { getLoadingState } from "utils/dash3";

const pad = (value: number, length: number) => String(value).padStart(length, "0");

const formatCountdown = (props: CountdownRenderProps, format: string) => {
    const milliseconds = pad(props.milliseconds, 3);
    const unpad = (value: string) => String(Number(value));
    const values: Record<string, string> = {
        D: unpad(props.formatted.days),
        DD: props.formatted.days,
        H: unpad(props.formatted.hours),
        HH: props.formatted.hours,
        m: unpad(props.formatted.minutes),
        mm: props.formatted.minutes,
        s: unpad(props.formatted.seconds),
        ss: props.formatted.seconds,
        S: milliseconds.slice(0, 1),
        SS: milliseconds.slice(0, 2),
        SSS: milliseconds,
    };
    return format.replace(/DD|D|HH|H|mm|m|ss|s|SSS|SS|S/g, (token) => values[token]);
};

/** Countdown timer powered by react-countdown. */
const CountDown = ({
    date,
    daysInHours = false,
    zeroPadTime = 2,
    zeroPadDays = 2,
    controlled = false,
    intervalDelay = 1000,
    precision = 0,
    autoStart = true,
    overtime = false,
    format = "HH:mm:ss",
    completedContent,
    emitTicks = false,
    operation,
    status: _status,
    total: _total,
    days: _days,
    hours: _hours,
    minutes: _minutes,
    seconds: _seconds,
    milliseconds: _milliseconds,
    completed: _completed,
    n_start,
    n_pause,
    n_stop,
    n_complete,
    id,
    key: _key,
    setProps,
    loading_state,
    ...spanProps
}: CountDownProps) => {
    void [_status, _total, _days, _hours, _minutes, _seconds, _milliseconds, _completed, _key];
    const countdownRef = useRef<ReactCountdown>(null);
    const previousDate = useRef(date);
    const published = useRef<Record<string, unknown>>({});
    const countersRef = useRef({
        starts: n_start || 0,
        pauses: n_pause || 0,
        stops: n_stop || 0,
        completes: n_complete || 0,
    });

    useEffect(() => {
        countersRef.current.starts = Math.max(countersRef.current.starts, n_start || 0);
        countersRef.current.pauses = Math.max(countersRef.current.pauses, n_pause || 0);
        countersRef.current.stops = Math.max(countersRef.current.stops, n_stop || 0);
        countersRef.current.completes = Math.max(countersRef.current.completes, n_complete || 0);
    }, [n_complete, n_pause, n_start, n_stop]);

    const emit = (time: CountdownTimeDelta, status: CountDownStatus, counter?: keyof typeof countersRef.current) => {
        const updates: Record<string, unknown> = {
            status,
            total: time.total,
            days: time.days,
            hours: time.hours,
            minutes: time.minutes,
            seconds: time.seconds,
            milliseconds: time.milliseconds,
            completed: time.completed,
        };
        if (counter) {
            countersRef.current[counter] += 1;
            const propName = `n_${counter.replace(/s$/, "")}`;
            updates[propName] = countersRef.current[counter];
        }
        const changed = Object.fromEntries(
            Object.entries(updates).filter(([key, value]) => published.current[key] !== value)
        );
        if (id && Object.keys(changed).length) {
            Object.assign(published.current, changed);
            setProps?.(changed);
        }
    };

    useEffect(() => {
        const timer = countdownRef.current;
        if (!timer || previousDate.current === date) return;
        previousDate.current = date;
        // A controlled date change renders without firing onTick.
        const time = timer.calcTimeDelta();
        const api = timer.getApi();
        emit(
            time,
            time.completed
                ? "completed"
                : api.isStarted()
                  ? "started"
                  : api.isPaused()
                    ? "paused"
                    : autoStart || _status === "stopped"
                      ? "stopped"
                      : "idle"
        );
    });

    useEffect(() => {
        if (!operation) return;
        const api = countdownRef.current?.getApi();
        if (operation === "start") api?.start();
        if (operation === "pause") api?.pause();
        if (operation === "stop") api?.stop();
        if (id) setProps?.({ operation: null });
    }, [id, operation, setProps]);

    return (
        <span {...spanProps} id={id} data-dash-is-loading={getLoadingState(loading_state) || undefined}>
            <ReactCountdown
                ref={countdownRef}
                date={date}
                daysInHours={daysInHours}
                zeroPadTime={zeroPadTime}
                zeroPadDays={zeroPadDays}
                controlled={controlled}
                intervalDelay={intervalDelay}
                precision={precision}
                autoStart={autoStart}
                overtime={overtime}
                renderer={(renderProps) =>
                    renderProps.completed && completedContent != null && !overtime
                        ? completedContent
                        : formatCountdown(renderProps, format)
                }
                onMount={(time) => emit(time, "idle")}
                onStart={(time) => emit(time, "started", "starts")}
                onPause={(time) => emit(time, "paused", "pauses")}
                onStop={(time) => emit(time, "stopped", "stops")}
                onTick={emitTicks ? (time) => emit(time, "started") : undefined}
                onComplete={(time) => emit(time, "completed", "completes")}
            />
        </span>
    );
};

export default CountDown;
