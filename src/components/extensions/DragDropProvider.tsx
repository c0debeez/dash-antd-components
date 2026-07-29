import React from "react";
import type { DragDropProviderProps } from "props/dndkit";

const LazyDragDropProvider = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd-kit" */ "../fragments/DndKit").then((module) => ({
        default: module.DragDropProvider,
    }))
);

/** Dash-compatible drag-and-drop context powered by @dnd-kit/react. */
const DragDropProvider = (props: DragDropProviderProps) => (
    <React.Suspense fallback={null}>
        <LazyDragDropProvider {...props} />
    </React.Suspense>
);

export default DragDropProvider;
