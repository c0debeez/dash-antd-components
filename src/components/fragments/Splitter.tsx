import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import AntdSplitter from "antd/es/splitter";
import type { SplitterProps as AntdSplitterProps } from "antd";
import { SplitterProps } from "props/layout";
import { omit } from "utils/object";
import { getChildProps, getLoadingState, renderDashComponents } from "utils/dash3";
import { resolveProp } from "utils/funcs";

const getPanelProps = (child: React.ReactNode): Record<string, unknown> => {
    if (!React.isValidElement(child)) {
        return {};
    }

    try {
        const dashProps = getChildProps(
            child as { props?: { componentPath?: unknown; _dashprivate_layout?: { type: unknown; props: unknown } } }
        );
        if (dashProps && typeof dashProps === "object") {
            return dashProps as Record<string, unknown>;
        }
    } catch {
        // Fall back to regular React props for non-Dash children.
    }

    return (child.props || {}) as Record<string, unknown>;
};

/** Splitter */
const Splitter = ({
    children,
    orientation = "horizontal",
    classNames,
    styles,
    loading_state,
    n_resize_end = 0,
    n_collapse = 0,
    n_dragger_double_click = 0,
    sizes,
    collapsed,
    setProps,
    ...others
}: SplitterProps) => {
    const childSizes = useMemo(
        () => React.Children.map(children, (child) => getPanelProps(child).size as number | string | undefined) || [],
        [children]
    );
    const [localSizes, setLocalSizes] = useState<Array<number | string | undefined> | undefined>(
        sizes !== undefined ? sizes : childSizes.some((size) => size !== undefined) ? childSizes : undefined
    );
    const eventCounts = useRef({
        resizes: n_resize_end,
        collapses: n_collapse,
        draggerDoubleClicks: n_dragger_double_click,
    });

    useEffect(() => {
        eventCounts.current.resizes = Math.max(eventCounts.current.resizes, n_resize_end);
        eventCounts.current.collapses = Math.max(eventCounts.current.collapses, n_collapse);
        eventCounts.current.draggerDoubleClicks = Math.max(
            eventCounts.current.draggerDoubleClicks,
            n_dragger_double_click
        );
    }, [n_collapse, n_dragger_double_click, n_resize_end]);
    useEffect(() => {
        if (sizes !== undefined) {
            setLocalSizes(sizes);
        }
    }, [sizes]);

    const semanticContext = useMemo(
        () => ({ props: { ...others, orientation, classNames, styles } }),
        [classNames, orientation, others, styles]
    );

    const onResize = useCallback((sizes: number[]) => {
        setLocalSizes(sizes);
    }, []);
    const onResizeEnd = useCallback(
        (sizes: number[]) => {
            eventCounts.current.resizes += 1;
            setLocalSizes(sizes);
            setProps?.({
                sizes,
                n_resize_end: eventCounts.current.resizes,
            });
        },
        [setProps]
    );
    const onCollapse = useCallback(
        (collapsed: boolean[], sizes: number[]) => {
            eventCounts.current.collapses += 1;
            setLocalSizes(sizes);
            setProps?.({ collapsed, sizes, n_collapse: eventCounts.current.collapses });
        },
        [setProps]
    );
    const onDraggerDoubleClick = useCallback(
        (index: number) => {
            eventCounts.current.draggerDoubleClicks += 1;
            setProps?.({
                draggerDoubleClickIndex: index,
                n_dragger_double_click: eventCounts.current.draggerDoubleClicks,
            });
        },
        [setProps]
    );

    return (
        <AntdSplitter
            orientation={orientation}
            classNames={resolveProp(classNames, semanticContext) as AntdSplitterProps["classNames"]}
            styles={resolveProp(styles, semanticContext) as AntdSplitterProps["styles"]}
            onResize={onResize}
            onResizeEnd={onResizeEnd}
            onCollapse={onCollapse}
            onDraggerDoubleClick={onDraggerDoubleClick}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(
                [
                    "setProps",
                    "sizes",
                    "collapsed",
                    "persistence",
                    "persisted_props",
                    "persistence_type",
                    "draggerDoubleClickIndex",
                    "n_resize_end",
                    "n_collapse",
                    "n_dragger_double_click",
                ],
                others as Record<string, unknown>
            )}
        >
            {React.Children.map(children, (child, index) => {
                if (React.isValidElement(child)) {
                    const childProps = getPanelProps(child);
                    const renderedProps = renderDashComponents(omit(["children"], childProps), []);
                    const effectiveSize = collapsed?.[index] ? 0 : localSizes?.[index];
                    if (effectiveSize !== undefined) {
                        renderedProps.size = effectiveSize;
                    }
                    return (
                        <AntdSplitter.Panel {...renderedProps} key={index}>
                            {child}
                        </AntdSplitter.Panel>
                    );
                }
            })}
        </AntdSplitter>
    );
};

export default Splitter;
