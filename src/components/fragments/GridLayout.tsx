import React, { useEffect, useRef, useState } from "react";
import theme from "antd/es/theme";
import isEqual from "lodash/isEqual";
import {
    GridLayout as Grid,
    DEFAULT_BREAKPOINTS,
    DEFAULT_COLS,
    findOrGenerateResponsiveLayout,
    getCompactor,
    type EventCallback,
} from "react-grid-layout";
import type { GridLayoutProps } from "props/extensions/GridLayout";
import { getLoadingState } from "utils/dash3";
import { useDashEventPublisher } from "utils/dashEvents";
import { useResizeObserver } from "utils/useResizeObserver";
import { arrangePanels, panelKeys, publicLayout } from "utils/gridLayout";
import "react-grid-layout/css/styles.css";
import "./GridLayout.css";

const pair = (values: number[] | undefined, fallback: number): [number, number] => [
    values?.[0] ?? fallback,
    values?.[1] ?? fallback,
];

export default function GridLayout(props: GridLayoutProps) {
    const {
        children,
        itemKeys,
        layout,
        layouts: layoutsProp,
        responsive,
        breakpoints: breakpointsProp,
        cols: colsProp,
        rowHeight = 48,
        margin,
        containerPadding,
        maxRows,
        autoSize = true,
        draggable = true,
        resizable = true,
        dragHandle,
        dragCancel,
        bounded = false,
        resizeHandles: resizeHandlesProp,
        compactType = "vertical",
        allowOverlap,
        preventCollision,
        breakpoint,
        currentLayout,
        events,
        setProps,
        className,
        style,
        loading_state,
        id,
        dir,
        lang,
        tabIndex,
        role,
        hidden,
    } = props;
    const layouts = layoutsProp ?? {};
    const cols = colsProp ?? (responsive ? DEFAULT_COLS : 12);
    const breakpoints = breakpointsProp ?? DEFAULT_BREAKPOINTS;
    const resizeHandles = resizeHandlesProp ?? ["se"];
    const { token } = theme.useToken();
    const { emitLazy } = useDashEventPublisher("grid-layout", events, setProps);
    const root = useRef<HTMLDivElement>(null);
    const [width, setWidth] = useState(0);

    useEffect(() => {
        if (typeof ResizeObserver !== "undefined") return;
        const measure = () => {
            const next = root.current?.clientWidth;
            if (next) setWidth(next);
        };
        measure();
        window.addEventListener("resize", measure);
        return () => window.removeEventListener("resize", measure);
    }, []);
    useResizeObserver(
        () => root.current,
        ({ contentRect }) => {
            // Keep mounted children alive while a tab or drawer is temporarily hidden.
            if (contentRect.width >= 1) setWidth(Math.floor(contentRect.width));
        },
        []
    );

    const panels = React.Children.toArray(children);
    const keys = panelKeys(panels, itemKeys);
    const points: Record<string, number> = breakpoints;
    const names = Object.keys(points).sort((a, b) => points[b] - points[a]);
    const active = responsive ? (names.find((name) => width >= points[name]) ?? names[names.length - 1]) : undefined;
    const counts: Record<string, number> = typeof cols === "number" ? {} : cols;
    const columns = Math.max(
        1,
        Math.floor(typeof cols === "number" ? cols : ((active ? counts[active] : undefined) ?? 12))
    );
    const compactor = getCompactor(compactType === "none" ? null : compactType, allowOverlap, preventCollision);
    const available = names.find((name) => layouts[name]);
    const authored = active ? (layouts[active] ?? (available ? layouts[available] : undefined)) : layout;
    const source =
        active && !layouts[active] && available
            ? findOrGenerateResponsiveLayout(layouts, points, active, available, columns, compactor, counts)
            : (authored ?? []);
    const arranged = arrangePanels(keys, source, columns, compactor);
    const normalized = publicLayout(arranged, authored ?? []);

    // Synchronize inferred positions and child changes without echoing controlled updates.
    useEffect(() => {
        if (!width) return;
        const changes: Record<string, unknown> = {};
        if (active) {
            if (active !== breakpoint) {
                changes.breakpoint = active;
                emitLazy("breakpointChange", "viewport", () => ({ breakpoint: active, cols: columns }));
            }
            if (!isEqual(currentLayout, normalized)) changes.currentLayout = normalized;
            const live = new Set(keys);
            const nextLayouts = Object.fromEntries(
                Object.entries(layouts).map(([name, items]) => [name, items.filter((item) => live.has(item.i))])
            );
            nextLayouts[active] = normalized;
            if (!isEqual(nextLayouts, layouts)) changes.layouts = nextLayouts;
        } else {
            if (breakpoint != null) changes.breakpoint = null;
            if (currentLayout != null) changes.currentLayout = null;
            if (!isEqual(layout, normalized)) changes.layout = normalized;
        }
        if (Object.keys(changes).length) setProps?.(changes);
    });

    const handle =
        (name: string, commit = false): EventCallback =>
        (next, oldItem, newItem) => {
            const result = publicLayout(next, normalized);
            if (commit && !isEqual(result, normalized)) {
                setProps?.(
                    active ? { layouts: { ...layouts, [active]: result }, currentLayout: result } : { layout: result }
                );
            }
            emitLazy(name, "interaction", () => ({
                i: newItem?.i ?? oldItem?.i,
                oldItem: oldItem ? publicLayout([oldItem], normalized)[0] : null,
                newItem: result.find((item) => item.i === newItem?.i) ?? null,
            }));
        };
    const attributes = Object.fromEntries(
        Object.entries(props).filter(([key]) => key.startsWith("aria-") || key.startsWith("data-"))
    );
    return (
        <div
            ref={root}
            id={id}
            lang={lang}
            dir={dir}
            role={role}
            tabIndex={tabIndex}
            hidden={hidden}
            {...attributes}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            className={["dac-grid-layout", className].filter(Boolean).join(" ")}
            style={
                {
                    "--dac-grid-primary": token.colorPrimary,
                    "--dac-grid-radius": token.borderRadiusLG + "px",
                    "--dac-grid-handle": token.colorTextSecondary,
                    ...style,
                } as React.CSSProperties
            }
        >
            {width > 0 && (
                <Grid
                    width={width}
                    autoSize={autoSize}
                    style={autoSize ? undefined : { height: "100%" }}
                    layout={normalized}
                    compactor={compactor}
                    gridConfig={{
                        cols: columns,
                        rowHeight,
                        margin: pair(margin, 16),
                        containerPadding: pair(containerPadding, 0),
                        maxRows: maxRows ?? Infinity,
                    }}
                    dragConfig={{ enabled: draggable, bounded, handle: dragHandle, cancel: dragCancel }}
                    resizeConfig={{ enabled: resizable, handles: resizeHandles }}
                    onDragStart={handle("dragStart")}
                    onDragStop={handle("dragStop", true)}
                    onResizeStart={handle("resizeStart")}
                    onResizeStop={handle("resizeStop", true)}
                >
                    {panels.map((panel, index) => (
                        <div key={keys[index]} data-grid-key={keys[index]}>
                            <div className="dac-grid-panel">{panel}</div>
                        </div>
                    ))}
                </Grid>
            )}
        </div>
    );
}
