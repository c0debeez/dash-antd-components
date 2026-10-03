import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { DroppableProps } from "props/extensions/DndKit";

const LazyDroppable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.Droppable,
    }))
);

/** Dash-compatible droppable HTML wrapper powered by @dnd-kit/react. */
const Droppable = (props: DroppableProps) => (
    <AsyncBoundary
        componentName="Droppable"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyDroppable {...props} />
    </AsyncBoundary>
);

export default Droppable;
