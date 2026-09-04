import React from "react";
import { RibbonProps } from "props/dataDisplay/Ribbon";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRibbon = React.lazy(() => import(/* webpackChunkName: "async-display" */ "../../fragments/Ribbon"));

/** Ribbon */
const Ribbon = ({ children, ...props }: RibbonProps) => (
    <AsyncBoundary
        componentName="Ribbon"
        group="data-display"
        componentProps={{ ...props, children } as unknown as Record<string, unknown>}
        fallback={<div style={{ width: "100%" }}>{children}</div>}
    >
        <LazyRibbon {...props}>{children}</LazyRibbon>
    </AsyncBoundary>
);

export default Ribbon;
