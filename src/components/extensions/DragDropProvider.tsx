import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { DragDropProviderProps } from "props/extensions/DndKit";

const LazyDragDropProvider = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.DragDropProvider,
    }))
);

/** Dash-compatible drag-and-drop context powered by @dnd-kit/react. */
const DragDropProvider = (props: DragDropProviderProps) => (
    <AsyncBoundary
        componentName="DragDropProvider"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyDragDropProvider {...props} />
    </AsyncBoundary>
);

export default DragDropProvider;
