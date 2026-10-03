import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { DraggableProps } from "props/extensions/DndKit";

const LazyDraggable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.Draggable,
    }))
);

/** Dash-compatible draggable HTML wrapper powered by @dnd-kit/react. */
const Draggable = (props: DraggableProps) => (
    <AsyncBoundary
        componentName="Draggable"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyDraggable {...props} />
    </AsyncBoundary>
);

export default Draggable;
