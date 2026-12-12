import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { GridLayoutProps } from "props/extensions/GridLayout";

const LazyGridLayout = React.lazy(() => import(/* webpackChunkName: "async-grid-layout" */ "../fragments/GridLayout"));

/** Draggable, resizable dashboard grid with optional container breakpoints. */
const GridLayout = (props: GridLayoutProps) => (
    <AsyncBoundary
        componentName="GridLayout"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyGridLayout {...props} />
    </AsyncBoundary>
);

export default GridLayout;
