import React from "react";
import type { DragOverlayProps } from "props/dndkit";

const LazyDragOverlay = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd-kit" */ "../fragments/DndKit").then((module) => ({
        default: module.DragOverlay,
    }))
);

/** Dash-compatible drag overlay powered by @dnd-kit/react. */
const DragOverlay = (props: DragOverlayProps) => (
    <React.Suspense fallback={null}>
        <LazyDragOverlay {...props} />
    </React.Suspense>
);

export default DragOverlay;
