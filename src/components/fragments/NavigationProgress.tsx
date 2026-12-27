import React, { useEffect, useId, useRef } from "react";
import antdTheme from "antd/es/theme";
import { NavigationProgressProps } from "props/extensions/NavigationProgress";
import { getLoadingStateTree } from "utils/dash3";
import { cleanAntdProps } from "utils/antd";
import "./NavigationProgress.css";

const defaultTemplate =
    '<div class="bar" role="bar"></div>' + '<div class="spinner" role="spinner"><div class="spinner-icon"></div></div>';

const clamp = (value: number) => Math.min(100, Math.max(0, value));

const findTarget = <T extends Element>(parent: ParentNode, selector: string) => {
    try {
        return parent.querySelector<T>(selector);
    } catch (error) {
        if (error instanceof DOMException && error.name === "SyntaxError") return null;
        throw error;
    }
};

/** NavigationProgress */
const NavigationProgress = ({
    id,
    className,
    style,
    key,
    children,
    initialProgress = 0,
    command,
    withinPortal = true,
    easing = "ease",
    speed = 200,
    trickle = true,
    trickleRate,
    stepInterval = 500,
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
    size = 2,
    zIndex = 9999,
    loading_state,
    ...others
}: NavigationProgressProps) => {
    const { token } = antdTheme.useToken();
    const instanceId = useId();
    const customTemplate = template !== undefined;
    const [purifier, setPurifier] = React.useState<typeof import("dompurify").default>();
    useEffect(() => {
        if (!customTemplate || purifier) return;
        let active = true;
        void import(/* webpackChunkName: "async-template" */ "dompurify").then(
            ({ default: sanitize }) => {
                if (active) setPurifier(() => sanitize);
            },
            (error) => {
                if (active) console.error("NavigationProgress: failed to load template sanitizer", error);
            }
        );
        return () => {
            active = false;
        };
    }, [customTemplate, purifier]);
    const isLoading = getLoadingStateTree(loading_state);
    const value = typeof progress === "number" && Number.isFinite(progress) ? clamp(progress) : null;
    const host = useRef<HTMLDivElement>(null);
    const { action, value: requested, commandId } = command ?? {};
    const revision = JSON.stringify([action, requested, commandId]);
    const lastCommand = useRef("");
    const manual = useRef<"running" | "paused" | "reset" | "complete" | null>(null);
    const amount = useRef(0);
    const automatic = spinning || (children != null && isLoading);
    const indicator = useRef<{ root: HTMLDivElement; bar: HTMLElement } | null>(null);
    const exitDelay = useRef(0);
    React.useLayoutEffect(() => {
        exitDelay.current = removeOnUnmount ? 0 : Math.max(0, speed);
    }, [removeOnUnmount, speed]);
    const startedAt = useRef<number | null>(null);
    useEffect(
        () => () => {
            const root = indicator.current?.root;
            if (!root?.isConnected) return;
            if (!exitDelay.current) return root.remove();
            root.style.transition = "opacity " + exitDelay.current + "ms linear";
            root.style.opacity = "0";
            window.setTimeout(() => root.remove(), exitDelay.current);
        },
        []
    );

    useEffect(() => {
        indicator.current?.root.remove();
        indicator.current = null;
        const root = document.createElement("div");
        root.dataset.dacNavigationProgress = instanceId;
        root.className = "dac-navigation-progress";
        root.setAttribute("role", "progressbar");
        root.setAttribute("aria-label", "Navigation");

        if (template === undefined) root.innerHTML = defaultTemplate;
        else if (purifier)
            root.append(
                purifier.sanitize(template, {
                    RETURN_DOM_FRAGMENT: true,
                    USE_PROFILES: { html: true },
                    FORBID_TAGS: ["style", "form", "input", "button"],
                })
            );
        else return;
        const bar = findTarget<HTMLElement>(root, barSelector);
        if (!bar) return;
        bar.classList.add("bar");
        const spinner = findTarget(root, spinnerSelector);
        if (!showSpinner) spinner?.remove();
        else spinner?.classList.add("spinner");
        indicator.current = { root, bar };
    }, [instanceId, parent, template, purifier, barSelector, spinnerSelector, showSpinner]);

    useEffect(() => {
        const current = indicator.current;
        if (!current) return;
        const { root } = current;
        root.style.setProperty("--dac-bar-color", color && CSS.supports("color", color) ? color : token.colorPrimary);
        root.style.setProperty("--dac-bar-height", Math.max(size, 0) + "px");
        root.style.setProperty("--dac-bar-z", String(zIndex));
    }, [
        color,
        token.colorPrimary,
        size,
        zIndex,
        instanceId,
        parent,
        template,
        purifier,
        barSelector,
        spinnerSelector,
        showSpinner,
    ]);

    useEffect(() => {
        const current = indicator.current;
        const target = withinPortal ? findTarget(document, parent) : host.current;
        if (!current) return;
        const { root, bar } = current;
        if (!target) {
            root.remove();
            return;
        }
        root.classList.toggle("dac-navigation-progress-local", target !== document.body);
        // Commands are edges, not persistent inputs. Never replay a step on a style change.
        if (value !== null || !action) {
            manual.current = null;
            lastCommand.current = revision;
        } else if (revision !== lastCommand.current) {
            lastCommand.current = revision;
            const step = typeof requested === "number" && Number.isFinite(requested) ? requested : undefined;
            if (action === "start") {
                if (!root.isConnected || amount.current >= 100) amount.current = clamp(initialProgress);
                manual.current = "running";
            } else if (action === "stop") {
                manual.current = amount.current > 0 && amount.current < 100 ? "paused" : "reset";
            } else if (action === "reset" || action === "complete") {
                manual.current = action;
                amount.current = 0;
            } else if (action === "set" || action === "increment" || action === "decrement") {
                const delta = Math.abs(step ?? 1) * (action === "decrement" ? -1 : 1);
                amount.current = clamp(action === "set" ? (step ?? 0) : amount.current + delta);
                if (amount.current >= 100) manual.current = "complete";
                else if (manual.current !== "running") manual.current = "paused";
            }
        }
        const mode = manual.current;
        const running = value === null && (mode === "running" || (mode === null && automatic));
        const active = value !== null ? value < 100 : running || mode === "paused";
        let timer: number;
        const duration = Math.max(0, speed);
        const move = (amount: number) => {
            root.setAttribute("aria-valuenow", String(amount));
            const offset = amount - 100 + "%";
            bar.style.transition =
                (positionUsing === "margin" ? "margin-left" : "transform") + " " + duration + "ms " + easing;
            bar.style.marginLeft = positionUsing === "margin" ? offset : "";
            bar.style.transform =
                positionUsing === "margin"
                    ? "none"
                    : positionUsing === "translate"
                      ? "translateX(" + offset + ")"
                      : "translate3d(" + offset + ",0,0)";
        };
        const advance = () => {
            const previous = amount.current;
            if (previous >= 99) return;
            const step = trickleRate ?? (previous < 20 ? 10 : previous < 50 ? 4 : previous < 80 ? 2 : 1);
            if (step <= 0) return;
            amount.current = Math.min(99, previous + step);
            move(amount.current);
            timer = window.setTimeout(advance, Math.max(16, stepInterval));
        };
        const show = () => {
            root.style.transition = "";
            root.style.opacity = "1";
            if (root.parentElement !== target) {
                root.classList.toggle(
                    "dac-position-parent",
                    target !== document.body &&
                        (getComputedStyle(target).position === "static" ||
                            !!target.querySelector(":scope > .dac-position-parent"))
                );
                target.append(root);
                bar.getBoundingClientRect();
            }
            if (value !== null) amount.current = value;
            else if (running && amount.current === 0) amount.current = clamp(initialProgress || 10);
            move(amount.current);
            if (running && trickle) timer = window.setTimeout(advance, Math.max(16, stepInterval));
        };
        const finish = () => {
            amount.current = 0;
            move(100);
            root.style.transition = "opacity " + duration + "ms linear " + duration + "ms";
            root.style.opacity = "0";
            timer = window.setTimeout(() => root.remove(), duration * 2);
        };
        if (active) {
            startedAt.current ??= Date.now();
            const remaining = delay - (Date.now() - startedAt.current);
            if (root.isConnected || remaining <= 0) show();
            else timer = window.setTimeout(show, remaining);
        } else {
            startedAt.current = null;
            if (mode === "reset") root.remove();
            else if (root.isConnected) timer = window.setTimeout(finish, Math.max(0, finishDelay));
        }
        return () => window.clearTimeout(timer);
    }, [
        automatic,
        action,
        requested,
        revision,
        withinPortal,
        value,
        delay,
        finishDelay,
        initialProgress,
        speed,
        easing,
        positionUsing,
        trickle,
        trickleRate,
        stepInterval,
        instanceId,
        parent,
        template,
        purifier,
        barSelector,
        spinnerSelector,
        showSpinner,
    ]);

    return (
        <div
            ref={host}
            id={id}
            className={className}
            style={style}
            key={key}
            data-dash-is-loading={isLoading || undefined}
            {...cleanAntdProps(others as unknown as Record<string, unknown>)}
        >
            {children}
        </div>
    );
};

NavigationProgress._dashprivate_isLoadingComponent = true;

export default NavigationProgress;
