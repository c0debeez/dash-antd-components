import React from "react";
import type { SortableProps } from "props/extensions/DndKit";

const LazySortable = React.lazy(() =>
    import(/* webpackChunkName: "async-dnd" */ "../fragments/DndKit").then((module) => ({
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
