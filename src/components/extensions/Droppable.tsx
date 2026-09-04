import React from "react";
import type { DroppableProps } from "props/extensions/DndKit";

const LazyDroppable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.Droppable,
    }))
);

/** Dash-compatible droppable HTML wrapper powered by @dnd-kit/react. */
const Droppable = (props: DroppableProps) => (
    <React.Suspense fallback={null}>
        <LazyDroppable {...props} />
    </React.Suspense>
);

export default Droppable;
