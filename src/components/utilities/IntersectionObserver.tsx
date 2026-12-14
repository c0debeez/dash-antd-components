import React, { useEffect, useRef } from "react";
import { IntersectionObserverProps } from "props/utilities/IntersectionObserver";
import { getLoadingState, stringifyId } from "utils/dash3";
import { omit } from "utils/object";
import { watchObserverTargets } from "utils/observerTargets";

/** Observe whether an element intersects the viewport or a scroll container. */
const IntersectionObserver = ({
    id,
    children,
    target,
    root,
    rootMargin = "0px",
    threshold = 0,
    once = false,
    disabled = false,
    n_enters = 0,
    n_leaves = 0,
    setProps,
    loading_state,
    ...domProps
}: IntersectionObserverProps) => {
    const wrapper = useRef<HTMLDivElement>(null);
    const targetId = target == null ? undefined : stringifyId(target);
    const rootId = root == null ? undefined : stringifyId(root);
    const hasWrapper = targetId === undefined && children != null;
    const loading = getLoadingState(loading_state);
    const thresholdKey = (Array.isArray(threshold) ? threshold : [threshold])
        .filter((ratio) => Number.isFinite(ratio) && ratio >= 0 && ratio <= 1)
        .sort((a, b) => a - b)
        .join(",");
    const last = useRef<{
        target: HTMLElement;
        root: HTMLElement | null;
        inView: boolean;
        intersectionRatio: number;
        thresholdKey: string;
        rootMargin: string;
    }>();
    const current = useRef({ setProps, n_enters, n_leaves, inputEnters: n_enters, inputLeaves: n_leaves });
    if (current.current.inputEnters !== n_enters) {
        current.current.inputEnters = n_enters;
        current.current.n_enters = n_enters;
    }
    if (current.current.inputLeaves !== n_leaves) {
        current.current.inputLeaves = n_leaves;
        current.current.n_leaves = n_leaves;
    }
    current.current.setProps = setProps;

    useEffect(() => {
        if (disabled || typeof window.IntersectionObserver === "undefined") return undefined;
        const thresholds = thresholdKey ? thresholdKey.split(",").map(Number) : [0];
        return watchObserverTargets(targetId, rootId, wrapper.current, (element, rootElement) => {
            const previous = last.current;
            if (previous?.target !== element || previous.root !== rootElement) last.current = undefined;
            else if (
                once &&
                previous.inView &&
                previous.thresholdKey === thresholdKey &&
                previous.rootMargin === rootMargin
            ) {
                return undefined;
            }

            let active = true;
            let observer: InstanceType<typeof window.IntersectionObserver>;
            try {
                observer = new window.IntersectionObserver(
                    (entries) => {
                        if (!active) return;
                        for (const { intersectionRatio, isIntersecting } of entries) {
                            const inView = isIntersecting && intersectionRatio >= thresholds[0];
                            const previous = last.current;
                            last.current = {
                                target: element,
                                root: rootElement,
                                inView,
                                intersectionRatio,
                                thresholdKey,
                                rootMargin,
                            };
                            if (inView !== previous?.inView || intersectionRatio !== previous.intersectionRatio) {
                                const counters = current.current;
                                if (previous && inView !== previous.inView) {
                                    if (inView) counters.n_enters += 1;
                                    else counters.n_leaves += 1;
                                }
                                counters.setProps?.({
                                    inView,
                                    intersectionRatio,
                                    n_enters: counters.n_enters,
                                    n_leaves: counters.n_leaves,
                                });
                            }
                            if (once && inView) {
                                active = false;
                                observer.disconnect();
                                break;
                            }
                        }
                    },
                    { root: rootElement, rootMargin, threshold: thresholds }
                );
            } catch (error) {
                // Browsers reject malformed rootMargin strings in the constructor.
                if (error instanceof DOMException && error.name === "SyntaxError") return undefined;
                throw error;
            }
            observer.observe(element);
            return () => {
                active = false;
                observer.disconnect();
            };
        });
    }, [targetId, rootId, hasWrapper, rootMargin, thresholdKey, once, disabled]);

    return hasWrapper ? (
        <div
            {...omit(["inView", "intersectionRatio"], domProps)}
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

export default IntersectionObserver;
