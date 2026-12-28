import { useCallback, useLayoutEffect, useRef, useSyncExternalStore } from "react";
import theme from "antd/es/theme";
import type { MotionBase } from "props/extensions/Motion";
import { getLoadingState } from "utils/dash3";

const preference = () => window.matchMedia("(prefers-reduced-motion: reduce)");
function subscribe(notify: () => void) {
    const media = preference();
    media.addEventListener("change", notify);
    return () => media.removeEventListener("change", notify);
}

export function useMotion(props: MotionBase) {
    const {
        children,
        disabled,
        respectReducedMotion = true,
        duration,
        easing,
        setProps,
        loading_state,
        status,
        error,
        n_complete = 0,
        ...rest
    } = props;
    void status;
    void error;
    const { token } = theme.useToken();
    const reduced = useSyncExternalStore(
        subscribe,
        () => preference().matches,
        () => false
    );
    const skip = disabled || !token.motion || (respectReducedMotion && reduced);
    const ms = (value: string) => parseFloat(value) * (value.endsWith("ms") ? 1 : 1000);
    const curves: Record<string, string> = {
        easeIn: token.motionEaseInQuint,
        easeOut: token.motionEaseOut,
        easeInOut: token.motionEaseInOut,
    };
    const curve = easing && (Object.prototype.hasOwnProperty.call(curves, easing) ? curves[easing] : easing);
    const configurationError =
        duration != null && (!Number.isFinite(duration) || duration < 0)
            ? "Invalid animation duration"
            : curve && !CSS.supports("animation-timing-function", curve)
              ? "Invalid animation easing"
              : null;
    const count = useRef(n_complete);
    const callback = useRef(setProps);
    useLayoutEffect(() => {
        callback.current = setProps;
        count.current = Math.max(count.current, n_complete);
    }, [setProps, n_complete]);
    const publish = useCallback((state: NonNullable<MotionBase["status"]>, message: string | null = null) => {
        callback.current?.({ status: state, error: message });
    }, []);
    const complete = useCallback(() => {
        callback.current?.({ status: "finished", error: null, n_complete: ++count.current });
    }, []);
    return {
        children,
        attributes: { ...rest, "data-dash-is-loading": getLoadingState(loading_state) || undefined },
        configurationError,
        publish,
        complete,
        duration: skip ? 0 : (duration ?? ms(token.motionDurationSlow)),
        exitDuration: skip ? 0 : (duration ?? ms(token.motionDurationMid)),
        tapDuration: skip ? 0 : (duration ?? ms(token.motionDurationFast)),
        easing: curve || token.motionEaseOut,
        exitEasing: curve || token.motionEaseInQuint,
        layoutEasing: curve || token.motionEaseInOut,
    };
}
