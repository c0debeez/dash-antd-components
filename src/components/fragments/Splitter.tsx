import React, { useCallback } from "react";
import AntdSplitter from "antd/es/splitter";
import { SplitterProps } from "props/layout";
import { omit } from "ramda";
import { getChildProps, getLoadingState, renderDashComponents } from "utils/dash3";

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
    loading_state,
    n_resizes = 0,
    n_resize_starts = 0,
    n_resize_ends = 0,
    n_collapses = 0,
    n_dragger_double_clicks = 0,
    setProps,
    ...others
}: SplitterProps) => {
    const onResizeStart = useCallback(
        (sizes: number[]) => setProps?.({ sizes, n_resize_starts: n_resize_starts + 1 }),
        [n_resize_starts, setProps]
    );
    const onResize = useCallback(
        (sizes: number[]) => setProps?.({ sizes, n_resizes: n_resizes + 1 }),
        [n_resizes, setProps]
    );
    const onResizeEnd = useCallback(
        (sizes: number[]) => setProps?.({ sizes, n_resize_ends: n_resize_ends + 1 }),
        [n_resize_ends, setProps]
    );
    const onCollapse = useCallback(
        (collapsed: boolean[], sizes: number[]) => setProps?.({ collapsed, sizes, n_collapses: n_collapses + 1 }),
        [n_collapses, setProps]
    );
    const onDraggerDoubleClick = useCallback(
        (index: number) =>
            setProps?.({ draggerDoubleClickIndex: index, n_dragger_double_clicks: n_dragger_double_clicks + 1 }),
        [n_dragger_double_clicks, setProps]
    );

    return (
        <AntdSplitter
            orientation={orientation}
            onResizeStart={onResizeStart}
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
                    "draggerDoubleClickIndex",
                    "n_resizes",
                    "n_resize_starts",
                    "n_resize_ends",
                    "n_collapses",
                    "n_dragger_double_clicks",
                ],
                others as Record<string, unknown>
            )}
        >
            {React.Children.map(children, (child, index) => {
                if (React.isValidElement(child)) {
                    const childProps = getPanelProps(child);
                    const renderedProps = renderDashComponents(omit(["children"], childProps), []);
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
