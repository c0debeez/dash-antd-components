import React, { useCallback, useEffect, useRef } from "react";
import NProgressLib from "nprogress";
import { theme as antdTheme } from "antd";
import { TopProgressProps } from "props/extensions/TopProgress";
import "nprogress/nprogress.css";
import { getLoadingStateTree } from "utils/dash3";
import { cleanAntdProps } from "utils/antd";

type NProgressOptions = Parameters<typeof NProgressLib.configure>[0] & {
    trickleRate?: number;
};

const clampProgress = (value: number): number => Math.min(Math.max(value, 0), 1);

const getSafeCssColor = (value: string | undefined, fallback: string): string => {
    const candidate = value?.trim();
    if (!candidate) {
        return fallback;
    }
    if (typeof CSS !== "undefined" && CSS.supports?.("color", candidate)) {
        return candidate;
    }
    return fallback;
};

/** TopProgress */
const TopProgress = ({
    id,
    className,
    style,
    key,
    children,
    minimum = 0.08,
    easing = "ease",
    speed = 200,
    trickle = true,
    trickleRate = 0.02,
    trickleSpeed = 800,
    showSpinner = false,
    spinning = false,
    progress,
    delay = 0,
    finishDelay = 0,
    removeOnUnmount = true,
    parent = "body",
    template,
    barSelector = '[role="bar"]',
    spinnerSelector = '[role="spinner"]',
    positionUsing = "",
    color,
    height = 1,
    zIndex = 99999,
    loading_state,
    ...others
}: TopProgressProps) => {
    const { token } = antdTheme.useToken();
    const isLoading = getLoadingStateTree(loading_state);
    const shouldSpin = spinning || isLoading;
    const startTimerRef = useRef<number | null>(null);
    const finishTimerRef = useRef<number | null>(null);
    const ownsProgressRef = useRef(false);
    const removeOnUnmountRef = useRef(removeOnUnmount);
    const renderConfigKey = JSON.stringify([parent, template, barSelector, spinnerSelector, showSpinner]);
    const renderConfigKeyRef = useRef(renderConfigKey);

    const clearTimer = useCallback((timerRef: React.MutableRefObject<number | null>) => {
        if (timerRef.current !== null) {
            window.clearTimeout(timerRef.current);
            timerRef.current = null;
        }
    }, []);

    const clearTimers = useCallback(() => {
        clearTimer(startTimerRef);
        clearTimer(finishTimerRef);
    }, [clearTimer]);

    useEffect(() => {
        removeOnUnmountRef.current = removeOnUnmount;
    }, [removeOnUnmount]);

    useEffect(() => {
        if (renderConfigKeyRef.current !== renderConfigKey && ownsProgressRef.current) {
            NProgressLib.remove();
            ownsProgressRef.current = false;
        }
        renderConfigKeyRef.current = renderConfigKey;

        const options: NProgressOptions = {
            minimum,
            easing,
            speed,
            trickle,
            trickleRate,
            showSpinner,
            trickleSpeed,
            parent,
            barSelector,
            spinnerSelector,
            positionUsing,
        };
        if (template !== undefined) {
            options.template = template;
        }
        NProgressLib.configure(options);
    }, [
        minimum,
        easing,
        speed,
        trickle,
        trickleRate,
        showSpinner,
        trickleSpeed,
        parent,
        template,
        barSelector,
        spinnerSelector,
        positionUsing,
        renderConfigKey,
    ]);

    useEffect(() => {
        clearTimers();

        const numericProgress =
            typeof progress === "number" && Number.isFinite(progress) ? clampProgress(progress) : null;
        const shouldShow = shouldSpin || (numericProgress !== null && numericProgress < 1);

        if (shouldShow) {
            const show = () => {
                startTimerRef.current = null;
                ownsProgressRef.current = true;
                if (numericProgress !== null) {
                    NProgressLib.set(numericProgress);
                } else {
                    NProgressLib.start();
                }
            };

            if (ownsProgressRef.current) {
                show();
            } else {
                startTimerRef.current = window.setTimeout(show, Math.max(delay, 0));
            }
        } else if (ownsProgressRef.current) {
            finishTimerRef.current = window.setTimeout(
                () => {
                    finishTimerRef.current = null;
                    NProgressLib.done();
                    ownsProgressRef.current = false;
                },
                Math.max(finishDelay, 0)
            );
        }

        return clearTimers;
    }, [shouldSpin, progress, delay, finishDelay, renderConfigKey, clearTimers]);

    useEffect(
        () => () => {
            clearTimers();
            if (removeOnUnmountRef.current && ownsProgressRef.current) {
                NProgressLib.remove();
                ownsProgressRef.current = false;
            }
        },
        [clearTimers]
    );

    const progressColor = getSafeCssColor(color, token.colorPrimary);
    const customStyle = `
            #nprogress .bar {
                background: ${progressColor};
                height: ${Math.max(height, 0)}px;
                z-index: ${zIndex};
            }
            #nprogress .peg {
                box-shadow: 0 0 10px ${progressColor}, 0 0 5px ${progressColor};
            }
            #nprogress .spinner {
                z-index: ${zIndex};
            }
            #nprogress .spinner-icon {
                border-top-color: ${progressColor};
                border-left-color: ${progressColor};
            }
        `;
    return (
        <div
            id={id}
            className={className}
            style={style}
            key={key}
            data-dash-is-loading={isLoading || undefined}
            {...cleanAntdProps(others as unknown as Record<string, unknown>)}
        >
            <style>{customStyle}</style>
            {children}
        </div>
    );
};

TopProgress._dashprivate_isLoadingComponent = true;

export default TopProgress;
