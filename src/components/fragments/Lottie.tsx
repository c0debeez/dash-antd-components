import { Lottie as ReactLottie } from "lottie-react";
import type {
    LottieHandle,
    LottieSeekTarget as ReactLottieSeekTarget,
    LottieSegments as ReactLottieSegments,
    LottieSubscriptions,
} from "lottie-react";
import React, { useEffect, useMemo, useRef } from "react";
import type { LottieProps } from "props/extensions/Lottie";
import { getLoadingState } from "utils/dash3";
import cloneDeep from "lodash/cloneDeep";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";

/** Runtime adapter for lottie-react. */
const Lottie = ({
    src,
    autoplay = true,
    loop = true,
    speed = 1,
    direction = "forward",
    renderer = "svg",
    rendererSettings,
    segment,
    assetsPath,
    operation,
    seekTarget,
    segments,
    queueSegments = false,
    status: _status,
    ready: _ready,
    error: _error,
    marker: _marker,
    n_ready,
    n_play,
    n_pause,
    n_stop,
    n_complete,
    n_loop_complete,
    id,
    className,
    style,
    tabIndex,
    role,
    dir,
    lang,
    hidden,
    loading_state,
    setProps,
    ...otherProps
}: LottieProps) => {
    void _status;
    void _ready;
    void _error;
    void _marker;

    const sourceKey = useDeepCompareSignal(src);
    const [readySource, setReadySource] = React.useState<number | null>(null);
    // lottie-web annotates nested layers. Keep its copy stable for equivalent Dash inputs.
    const animation = useMemo(() => cloneDeep(src), [sourceKey]); // eslint-disable-line react-hooks/exhaustive-deps
    const handleRef = useRef<LottieHandle | null>(null);
    const setPropsRef = useRef(setProps);
    setPropsRef.current = setProps;
    const countersRef = useRef({
        ready: n_ready || 0,
        play: n_play || 0,
        pause: n_pause || 0,
        stop: n_stop || 0,
        complete: n_complete || 0,
        loopComplete: n_loop_complete || 0,
    });

    useEffect(() => {
        countersRef.current.ready = Math.max(countersRef.current.ready, n_ready || 0);
        countersRef.current.play = Math.max(countersRef.current.play, n_play || 0);
        countersRef.current.pause = Math.max(countersRef.current.pause, n_pause || 0);
        countersRef.current.stop = Math.max(countersRef.current.stop, n_stop || 0);
        countersRef.current.complete = Math.max(countersRef.current.complete, n_complete || 0);
        countersRef.current.loopComplete = Math.max(countersRef.current.loopComplete, n_loop_complete || 0);
    }, [n_complete, n_loop_complete, n_pause, n_play, n_ready, n_stop]);

    useEffect(() => {
        if (id) setPropsRef.current?.({ ready: false, error: null, status: "loading", marker: null });
    }, [id, sourceKey]);

    const subscriptions = useMemo<Partial<LottieSubscriptions>>(
        () => ({
            ready: () => {
                setReadySource(sourceKey);
                countersRef.current.ready += 1;
                if (id) setPropsRef.current?.({ ready: true, error: null, n_ready: countersRef.current.ready });
            },
            play: () => {
                countersRef.current.play += 1;
                if (id) setPropsRef.current?.({ n_play: countersRef.current.play });
            },
            pause: () => {
                countersRef.current.pause += 1;
                if (id) setPropsRef.current?.({ n_pause: countersRef.current.pause });
            },
            stop: () => {
                countersRef.current.stop += 1;
                if (id) setPropsRef.current?.({ n_stop: countersRef.current.stop });
            },
            complete: () => {
                countersRef.current.complete += 1;
                if (id) setPropsRef.current?.({ n_complete: countersRef.current.complete });
            },
            loopCompleted: () => {
                countersRef.current.loopComplete += 1;
                if (id) setPropsRef.current?.({ n_loop_complete: countersRef.current.loopComplete });
            },
            marker: ({ marker }) => {
                if (id) setPropsRef.current?.({ marker });
            },
            newState: ({ state }) => {
                if (id) setPropsRef.current?.({ status: state });
            },
            error: ({ error }) => {
                setReadySource(null);
                if (id)
                    setPropsRef.current?.({
                        ready: false,
                        status: "error",
                        error: error.message || String(error),
                    });
            },
        }),
        [id, sourceKey]
    );

    useEffect(() => {
        const handle = handleRef.current;
        if (!operation || !handle) return;
        if (operation !== "reload" && readySource !== sourceKey) return;

        if (operation === "play") handle.play();
        else if (operation === "pause") handle.pause();
        else if (operation === "stop") handle.stop();
        else if (operation === "reload") {
            setReadySource(null);
            handle.reload();
        } else if (operation === "seek" && seekTarget !== undefined) {
            handle.seek(seekTarget as ReactLottieSeekTarget);
        } else if (operation === "playSegments" && segments !== undefined) {
            handle.playSegments(segments as ReactLottieSegments, { queue: queueSegments });
        } else if (operation === "resetSegments") handle.resetSegments();

        if (id) setPropsRef.current?.({ operation: null });
    }, [id, operation, queueSegments, readySource, seekTarget, segments, sourceKey]);

    const forwardedAttributes = Object.fromEntries(
        Object.entries(otherProps).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );

    return (
        <ReactLottie
            {...forwardedAttributes}
            id={id}
            className={className}
            style={{ width: "100%", height: 300, ...style }}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            src={animation}
            autoplay={autoplay}
            loop={loop}
            speed={speed}
            direction={direction}
            renderer={renderer}
            rendererSettings={rendererSettings}
            segment={segment as [number, number] | undefined}
            assetsPath={assetsPath}
            subscriptions={subscriptions}
            lottieRef={handleRef}
        />
    );
};

export default Lottie;
