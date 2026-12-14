import React from "react";
import type { MermaidProps } from "props/extensions/Mermaid";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyMermaid = React.lazy(() => import(/* webpackChunkName: "async-mermaid" */ "../fragments/Mermaid"));

/** Render a Mermaid diagram with a highlighted source view and SVG/PNG downloads. */
const Mermaid = (props: MermaidProps) => (
    <AsyncBoundary
        componentName="Mermaid"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMermaid {...props} />
    </AsyncBoundary>
);

export default Mermaid;
