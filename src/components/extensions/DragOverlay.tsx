import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { DragOverlayProps } from "props/extensions/DndKit";

const LazyDragOverlay = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.DragOverlay,
    }))
);

/** Dash-compatible drag overlay powered by @dnd-kit/react. */
const DragOverlay = (props: DragOverlayProps) => (
    <AsyncBoundary
        componentName="DragOverlay"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyDragOverlay {...props} />
    </AsyncBoundary>
);

export default DragOverlay;
