import React from "react";
import type { MermaidProps } from "props/extensions/Mermaid";
import { AsyncBoundary } from "./AsyncBoundary";

const LazyMermaid = React.lazy(() => import(/* webpackChunkName: "async-mermaid" */ "./Mermaid"));

const MermaidView = (props: Omit<MermaidProps, "setProps">) => (
    <AsyncBoundary
        componentName="Mermaid"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMermaid {...props} />
    </AsyncBoundary>
);

export default MermaidView;
