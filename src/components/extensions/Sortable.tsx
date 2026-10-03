import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { SortableProps } from "props/extensions/DndKit";

const LazySortable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
        default: module.Sortable,
    }))
);

/** Dash-compatible sortable HTML wrapper powered by @dnd-kit/react. */
const Sortable = (props: SortableProps) => (
    <AsyncBoundary
        componentName="Sortable"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazySortable {...props} />
    </AsyncBoundary>
);

export default Sortable;
