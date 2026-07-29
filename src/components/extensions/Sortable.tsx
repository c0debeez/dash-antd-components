import React from "react";
import type { SortableProps } from "props/dndkit";

const LazySortable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd-kit" */ "../fragments/DndKit").then((module) => ({
        default: module.Sortable,
    }))
);

/** Dash-compatible sortable HTML wrapper powered by @dnd-kit/react. */
const Sortable = (props: SortableProps) => (
    <React.Suspense fallback={null}>
        <LazySortable {...props} />
    </React.Suspense>
);

export default Sortable;
