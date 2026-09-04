import React from "react";
import type { DraggableProps } from "props/extensions/DndKit";

const LazyDraggable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.Draggable,
    }))
);

/** Dash-compatible draggable HTML wrapper powered by @dnd-kit/react. */
const Draggable = (props: DraggableProps) => (
    <React.Suspense fallback={null}>
        <LazyDraggable {...props} />
    </React.Suspense>
);

export default Draggable;
