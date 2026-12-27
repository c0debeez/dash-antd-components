import React, { useCallback, useContext, useId, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ConfigContext } from "antd/es/config-provider";
import AntdLayout from "antd/es/layout";
import antdTheme from "antd/es/theme";
import { SiderProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { omit } from "utils/object";
import { getLoadingState, stringifyId } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import "./Sider.css";

const pixelWidth = (width: string | number) =>
    typeof width === "number" || /^\d+(?:\.\d+)?(?:px)?$/i.test(width.trim()) ? parseFloat(String(width)) : undefined;

const nonNegative = (value: number | undefined, fallback: number) =>
    typeof value === "number" && Number.isFinite(value) ? Math.max(0, value) : fallback;

type Drag = { id: number; startX: number; startWidth: number; width: number; handle: HTMLDivElement };

function ResizeGuide({ handle, offset }: { handle: HTMLDivElement; offset: number }) {
    const ref = useRef<HTMLSpanElement>(null);
    useLayoutEffect(() => {
        const guide = ref.current;
        const view = handle.ownerDocument.defaultView;
        if (!guide || !view) return;
        // Resolve scoped theme variables before crossing the portal boundary.
        const style = view.getComputedStyle(handle);
        guide.style.backgroundColor = style.color;
        guide.style.zIndex = style.getPropertyValue("--dac-sider-guide-z-index").trim() || "1000";
        const align = () => {
            const rect = handle.getBoundingClientRect();
            guide.style.left = `${rect.left + rect.width / 2}px`;
            guide.style.top = `${rect.top}px`;
            guide.style.height = `${rect.height}px`;
        };
        align();
        view.addEventListener("scroll", align, true);
        view.addEventListener("resize", align);
        return () => {
            view.removeEventListener("scroll", align, true);
            view.removeEventListener("resize", align);
        };
    }, [handle]);
    return createPortal(
        <span
            ref={ref}
            aria-hidden="true"
            className="dac-sider-resize-guide"
            style={{ transform: `translateX(calc(${offset}px - 50%))` }}
        />,
        handle.ownerDocument.body
    );
}

/** Sider */
const Sider = ({
    children,
    collapsed,
    collapsedWidth = 80,
    collapsible = false,
    defaultCollapsed = false,
    reverseArrow = false,
    theme = "dark",
    width = 200,
    resizable,
    n_resize_end = 0,
    style,
    classNames,
    styles,
    loading_state,
    setProps,
    persistence,
    ...others
}: SiderProps) => {
    const initialBreakpoint = useRef(true);
    const preserveCollapsed = useRef(false);
    const root = useRef<HTMLDivElement>(null);
    const localId = useId();
    const id = others.id == null ? (resizable ? localId : undefined) : stringifyId(others.id);
    const [localCollapsed, setLocalCollapsed] = useState(defaultCollapsed);
    const [broken, setBroken] = useState(false);
    const [committedWidth, setCommittedWidth] = useState<{ source: typeof width; width: number }>();
    const [preview, setDraft] = useState<Pick<Drag, "width" | "handle" | "startWidth">>();
    const draft = preview?.width;
    const [size, setSize] = useState({ available: Infinity, actual: 0 });
    const drag = useRef<Drag>(undefined);
    const counter = useRef(n_resize_end);
    const initialWidth = useRef(width);
    const initialMeasuredWidth = useRef<number>(undefined);
    const { direction, locale } = useContext(ConfigContext);
    const { token } = antdTheme.useToken();
    const config = typeof resizable === "object" && resizable ? resizable : {};
    const rtl = (others.dir && others.dir !== "auto" ? others.dir : direction) === "rtl";
    const side = config.placement ?? (rtl !== reverseArrow ? "right" : "left");
    const sign = side === "left" ? 1 : -1;
    const active = Boolean(resizable) && !(collapsed ?? localCollapsed) && !(others.breakpoint && broken);
    const lazy = config.lazy !== false;
    const expandedWidth = committedWidth?.source === width ? committedWidth.width : width;
    const max = Math.max(0, Math.min(size.available, nonNegative(config.max, Infinity)));
    const min = Math.min(max, nonNegative(config.min, 120));
    const constrain = (value: number) => Math.min(max, Math.max(min, Math.round(value)));
    const currentWidth = pixelWidth(expandedWidth) ?? size.actual;
    const stopDrag = useCallback(() => {
        const current = drag.current;
        drag.current = undefined;
        if (current?.handle.hasPointerCapture(current.id)) {
            current.handle.releasePointerCapture(current.id);
        }
    }, []);

    useLayoutEffect(() => {
        setCommittedWidth(undefined);
    }, [width]);

    useLayoutEffect(() => {
        setDraft(undefined);
        return stopDrag;
    }, [active, lazy, side, stopDrag, width]);

    useLayoutEffect(() => {
        const node = root.current;
        if (!active || !node) return;
        const measure = () => {
            const actual = node.offsetWidth;
            // Ignore hidden geometry until a responsive or visibility change exposes it.
            const available = node.parentElement?.clientWidth || Infinity;
            if (
                actual > 0 &&
                pixelWidth(initialWidth.current) === undefined &&
                initialMeasuredWidth.current === undefined
            ) {
                initialMeasuredWidth.current = actual;
            }
            setSize((previous) =>
                previous.available === available && previous.actual === actual ? previous : { available, actual }
            );
        };
        measure();
        if (typeof ResizeObserver === "undefined") return;
        const observer = new ResizeObserver(measure);
        observer.observe(node);
        if (node.parentElement) observer.observe(node.parentElement);
        return () => observer.disconnect();
    }, [active]);

    const commit = (next: number, previous: number) => {
        const resized = constrain(next);
        if (Math.abs(resized - previous) < 0.5) return;
        setCommittedWidth({ source: width, width: resized });
        counter.current = Math.max(counter.current, n_resize_end) + 1;
        setProps?.({ width: resized, n_resize_end: counter.current });
    };
    const functionContext = { component: "Sider", id: others.id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdLayout.Sider
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdLayout.Sider
    >["styles"];
    const onBreakpoint = useCallback(
        (broken: boolean) => {
            // Ant Design expands on its initial desktop breakpoint notification.
            // Keep Dash's restored preference; subsequent breakpoint changes still apply.
            preserveCollapsed.current = initialBreakpoint.current && !broken && Boolean(persistence);
            initialBreakpoint.current = false;
            setBroken(broken);
            setProps?.({ breakpointBroken: broken });
        },
        [setProps, persistence]
    );
    const onCollapse = useCallback(
        (collapsed: boolean, type: "clickTrigger" | "responsive") => {
            if (type === "responsive" && !collapsed && preserveCollapsed.current) {
                preserveCollapsed.current = false;
                return;
            }
            setLocalCollapsed(collapsed);
            setProps?.({ collapsed, collapseType: type });
        },
        [setProps]
    );
    return (
        <AntdLayout.Sider
            ref={root}
            collapsed={collapsed}
            defaultCollapsed={defaultCollapsed}
            collapsedWidth={collapsedWidth}
            collapsible={collapsible}
            reverseArrow={reverseArrow}
            theme={theme}
            width={!lazy && active && draft !== undefined ? draft : expandedWidth}
            style={!lazy && active && draft !== undefined ? { ...style, transition: "none" } : style}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            onBreakpoint={onBreakpoint}
            onCollapse={onCollapse}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(omit(["breakpointBroken", "collapseType"], others as Record<string, unknown>))}
            id={id}
        >
            {children}
            {active && (
                <div
                    className="dac-sider-resize"
                    role="separator"
                    tabIndex={0}
                    aria-orientation="vertical"
                    aria-label={
                        config.ariaLabel ?? (locale?.locale?.startsWith("zh") ? "调整侧栏宽度" : "Resize sidebar")
                    }
                    aria-controls={id}
                    aria-valuemin={min}
                    aria-valuemax={Number.isFinite(max) ? max : undefined}
                    aria-valuenow={constrain(draft ?? currentWidth)}
                    data-dragging={draft !== undefined || undefined}
                    style={
                        {
                            [side === "left" ? "right" : "left"]: -4,
                            color: token.colorPrimary,
                            "--dac-sider-guide-z-index": token.zIndexPopupBase,
                        } as React.CSSProperties
                    }
                    onPointerDown={(event) => {
                        if (event.button !== 0 || !event.isPrimary || drag.current) return;
                        const startWidth = root.current?.offsetWidth ?? currentWidth;
                        if (!startWidth) return;
                        event.preventDefault();
                        const handle = event.currentTarget;
                        handle.focus({ preventScroll: true });
                        handle.setPointerCapture(event.pointerId);
                        drag.current = {
                            id: event.pointerId,
                            startX: event.clientX,
                            startWidth,
                            width: startWidth,
                            handle,
                        };
                        setDraft({ width: startWidth, startWidth, handle });
                    }}
                    onPointerMove={(event) => {
                        const current = drag.current;
                        if (current?.id !== event.pointerId) return;
                        current.width = constrain(current.startWidth + sign * (event.clientX - current.startX));
                        setDraft({ width: current.width, startWidth: current.startWidth, handle: current.handle });
                    }}
                    onPointerUp={(event) => {
                        const current = drag.current;
                        if (current?.id !== event.pointerId) return;
                        stopDrag();
                        setDraft(undefined);
                        if (current.width !== current.startWidth) commit(current.width, current.startWidth);
                    }}
                    onPointerCancel={(event) => {
                        if (drag.current?.id !== event.pointerId) return;
                        stopDrag();
                        setDraft(undefined);
                    }}
                    onLostPointerCapture={(event) => {
                        if (drag.current?.id !== event.pointerId) return;
                        stopDrag();
                        setDraft(undefined);
                    }}
                    onDoubleClick={() => {
                        const resetWidth = pixelWidth(initialWidth.current) ?? initialMeasuredWidth.current;
                        if (config.resetOnDoubleClick !== false && resetWidth !== undefined)
                            commit(resetWidth, currentWidth);
                    }}
                    onKeyDown={(event) => {
                        if (drag.current) {
                            if (event.key === "Escape") {
                                event.preventDefault();
                                event.stopPropagation();
                                stopDrag();
                                setDraft(undefined);
                            }
                            return;
                        }
                        const step = Math.max(1, nonNegative(config.step, 8)) * (event.shiftKey ? 5 : 1);
                        let next: number;
                        switch (event.key) {
                            case "ArrowLeft":
                                next = currentWidth - sign * step;
                                break;
                            case "ArrowRight":
                                next = currentWidth + sign * step;
                                break;
                            case "Home":
                                next = min;
                                break;
                            case "End":
                                next = max;
                                break;
                            default:
                                return;
                        }
                        if (!Number.isFinite(next)) return;
                        event.preventDefault();
                        event.stopPropagation();
                        commit(next, currentWidth);
                    }}
                >
                    {lazy && preview !== undefined && (
                        <ResizeGuide handle={preview.handle} offset={sign * (preview.width - preview.startWidth)} />
                    )}
                </div>
            )}
        </AntdLayout.Sider>
    );
};

export default Sider;
