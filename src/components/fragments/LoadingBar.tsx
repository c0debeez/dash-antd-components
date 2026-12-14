import React, { useEffect, useId, useRef } from "react";
import DOMPurify from "dompurify";
import { theme as antdTheme } from "antd";
import { LoadingBarProps } from "props/extensions/LoadingBar";
import { getLoadingStateTree } from "utils/dash3";
import { cleanAntdProps } from "utils/antd";
import "./LoadingBar.css";

const defaultTemplate =
    '<div class="bar" role="bar"><div class="peg"></div></div>' +
    '<div class="spinner" role="spinner"><div class="spinner-icon"></div></div>';

const clamp = (value: number) => Math.min(1, Math.max(0, value));

const findTarget = <T extends Element>(parent: ParentNode, selector: string) => {
    try {
        return parent.querySelector<T>(selector);
    } catch (error) {
        if (error instanceof DOMException && error.name === "SyntaxError") return null;
        throw error;
    }
};

/** LoadingBar */
const LoadingBar = ({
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
}: LoadingBarProps) => {
    const { token } = antdTheme.useToken();
    const instanceId = useId();
    const isLoading = getLoadingStateTree(loading_state);
    const value = typeof progress === "number" && Number.isFinite(progress) ? clamp(progress) : null;
    const active = value !== null ? value < 1 : spinning || isLoading;
    const indicator = useRef<{ root: HTMLDivElement; bar: HTMLElement; amount: number } | null>(null);
    const exitDelay = useRef(0);
    exitDelay.current = removeOnUnmount ? 0 : Math.max(0, speed);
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
        root.dataset.dacLoadingBar = instanceId;
        root.className = "dac-loading-bar";
        root.setAttribute("aria-hidden", "true");

        if (template === undefined) root.innerHTML = defaultTemplate;
        else
            root.append(
                DOMPurify.sanitize(template, {
                    RETURN_DOM_FRAGMENT: true,
                    USE_PROFILES: { html: true },
                    FORBID_TAGS: ["style", "form", "input", "button"],
                })
            );
        const bar = findTarget<HTMLElement>(root, barSelector);
        if (!bar) return;
        bar.classList.add("bar");
        const spinner = findTarget(root, spinnerSelector);
        if (!showSpinner) spinner?.remove();
        else spinner?.classList.add("spinner");
        indicator.current = { root, bar, amount: 0 };
    }, [instanceId, parent, template, barSelector, spinnerSelector, showSpinner]);

    useEffect(() => {
        const current = indicator.current;
        if (!current) return;
        const { root } = current;
        root.style.setProperty("--dac-bar-color", color && CSS.supports("color", color) ? color : token.colorPrimary);
        root.style.setProperty("--dac-bar-height", Math.max(height, 0) + "px");
        root.style.setProperty("--dac-bar-z", String(zIndex));
    }, [
        color,
        token.colorPrimary,
        height,
        zIndex,
        instanceId,
        parent,
        template,
        barSelector,
        spinnerSelector,
        showSpinner,
    ]);

    useEffect(() => {
        const current = indicator.current;
        const target = findTarget(document, parent);
        if (!current || !target) return;
        const { root, bar } = current;
        root.classList.toggle("dac-loading-bar-local", target !== document.body);
        let timer: number;
        const duration = Math.max(0, speed);
        const move = (amount: number) => {
            current.amount = amount;
            const offset = (amount - 1) * 100 + "%";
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
            move(Math.min(0.994, current.amount + Math.random() * Math.max(0, trickleRate)));
            timer = window.setTimeout(advance, Math.max(16, trickleSpeed));
        };
        const show = () => {
            root.style.transition = "";
            root.style.opacity = "1";
            if (!root.isConnected) {
                if (
                    target !== document.body &&
                    (getComputedStyle(target).position === "static" ||
                        target.querySelector(":scope > .dac-position-parent"))
                ) {
                    root.classList.add("dac-position-parent");
                }
                target.append(root);
                current.amount = 0;
                bar.getBoundingClientRect();
            }
            move(Math.max(clamp(minimum), value ?? (current.amount < 1 ? current.amount : 0)));
            if (value === null && trickle) timer = window.setTimeout(advance, Math.max(16, trickleSpeed));
        };
        const finish = () => {
            move(1);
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
            if (root.isConnected) timer = window.setTimeout(finish, Math.max(0, finishDelay));
        }
        return () => window.clearTimeout(timer);
    }, [
        active,
        value,
        delay,
        finishDelay,
        minimum,
        speed,
        easing,
        positionUsing,
        trickle,
        trickleRate,
        trickleSpeed,
        instanceId,
        parent,
        template,
        barSelector,
        spinnerSelector,
        showSpinner,
    ]);

    return (
        <div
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

LoadingBar._dashprivate_isLoadingComponent = true;

export default LoadingBar;
