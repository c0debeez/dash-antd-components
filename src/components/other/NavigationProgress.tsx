import React, { useEffect, useRef, useState } from "react";
import { NProgress } from "nprogress";
import { NavigationProgressProps } from "props/progress";
import { omit } from "ramda";

const NavigationProgress = (props: NavigationProgressProps) => {
    const {
        id,
        className,
        style,
        key,
        children,
        minimum = 0.33,
        easing = "ease",
        speed = 200,
        showSpinner = true,
        spinning = false,
        listenPropsMode = "default",
        excludeProps = [],
        includeProps = [],
        debug = false,
        color = "#29d",
        zIndex = 99999,
        loading_state,
        ...others
    } = props;
    NProgress.configure({
        minimum,
        easing,
        speed,
        showSpinner,
    });

    const [showSpinning, setShowSpinning] = useState(spinning);
    const timer = useRef<NodeJS.Timeout | null>(null);

    useEffect(() => {
        if (loading_state) {
            if (timer.current) {
                clearTimeout(timer.current);
            }

            if (loading_state.is_loading && !showSpinning) {
                const target = `${loading_state.component_name}.${loading_state.prop_name.split("@")[0]}`;

                if (
                    listenPropsMode === "default" ||
                    (listenPropsMode === "exclude" && excludeProps.indexOf(target) === -1) ||
                    (listenPropsMode === "include" && includeProps.indexOf(target) !== -1)
                ) {
                    if (debug) {
                        console.log(target);
                    }
                    setShowSpinning(true);
                    NProgress.start();
                }
            } else if (!loading_state.is_loading && showSpinning) {
                timer.current = setTimeout(() => {
                    setShowSpinning(false);
                    NProgress.done();
                });
            }
        }
    }, [loading_state, showSpinning, listenPropsMode, excludeProps, includeProps, debug]);
    const progressStyle = `
        #nprogress {
            pointer-events: none;
        }
        #nprogress .bar {
            background: ${color};
            position: fixed;
            z-index: ${zIndex};
            top: 0;
            left: 0;
            width: 100%;
            height: 2px;
        }
        #nprogress .peg {
            display: block;
            position: absolute;
            right: 0px;
            width: 100px;
            height: 100%;
            box-shadow: 0 0 10px ${color}, 0 0 5px ${color};
            opacity: 1.0;
            transform: rotate(3deg) translate(0px, -4px);
        }
        #nprogress .spinner {
            display: block;
            position: fixed;
            z-index: ${zIndex};
            top: 15px;
            right: 15px;
        }
        #nprogress .spinner-icon {
            width: 18px;
            height: 18px;
            box-sizing: border-box;
            border: solid 2px transparent;
            border-top-color: ${color};
            border-left-color: ${color};
            border-radius: 50%;
            animation: nprogress-spinner 400ms linear infinite;
        }
        @keyframes nprogress-spinner {
            0% {
                transform: rotate(0deg);
            }
            100% {
                transform: rotate(360deg);
            }
        }
    `;
    return (
        <div
            id={id}
            className={className}
            style={style}
            key={key}
            data-dash-is-loading={loading_state?.is_loading || undefined}
            {...omit(["setProps"], others)}
        >
            <style>{progressStyle}</style>
            {children}
        </div>
    );
};

NavigationProgress._dashprivate_isLoadingComponent = true;

NavigationProgress.defaultProps = {
    spinning: false,
    listenPropsMode: "default",
    excludeProps: [],
    includeProps: [],
    debug: false,
    color: "#29d",
    zIndex: 99999,
};

export default NavigationProgress;
