import React, { useEffect, useRef, useState } from "react";
import NProgressLib from "nprogress";
import { NProgressProps } from "../../props/progress";
import "nprogress/nprogress.css";
import { omit } from "ramda";
import { getLoadingState } from "../../utils/dash3";

/** NProgress */
const NProgress = ({
    id,
    className,
    style,
    key,
    children,
    minimum = 0.08,
    easing = "ease",
    speed = 200,
    trickleSpeed = 800,
    showSpinner = true,
    spinning = false,
    parent = "body",
    color = "#1677ff",
    zIndex = 99999,
    loading_state,
    ...others
}: NProgressProps) => {
    const isLoading = getLoadingState(loading_state);
    const [showSpinning, setShowSpinning] = useState(spinning);
    const timer = useRef<NodeJS.Timeout | null>(null);
    useEffect(() => {
        NProgressLib.configure({
            minimum,
            easing,
            speed,
            showSpinner,
            trickleSpeed,
            parent,
        });
    }, [minimum, easing, speed, showSpinner, trickleSpeed, parent]);
    useEffect(() => {
            if (timer.current) {
                clearTimeout(timer.current);
            }
            if (isLoading && !showSpinning) {
                setShowSpinning(true);
                NProgressLib.start();
            } else if (!isLoading && showSpinning) {
                timer.current = setTimeout(() => {
                    setShowSpinning(false);
                    NProgressLib.done();
                });
            }
        }, [isLoading, showSpinning]);
    const customStyle = `
            #nprogress .bar {
                background: ${color};
                z-index: ${zIndex};
            }
            #nprogress .peg {
                box-shadow: 0 0 10px ${color}, 0 0 5px ${color};
            }
            #nprogress .spinner {
                z-index: ${zIndex};
            }
            #nprogress .spinner-icon {
                border-top-color: ${color};
                border-left-color: ${color};
            }
        `;
    return (
        <div
            id={id}
            className={className}
            style={style}
            key={key}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
             <style>{customStyle}</style>
            {children}
        </div>
    );
};

NProgress._dashprivate_isLoadingComponent = true;

export default NProgress;
