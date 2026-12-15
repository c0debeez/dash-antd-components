import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { MarqueeProps } from "props/utilities/Marquee";

const LazyMarquee = React.lazy(() => import(/* webpackChunkName: "async-utilities" */ "../fragments/Marquee"));

/** Continuously scroll content in a horizontal, vertical, tilted or circular layout. */
const Marquee = (props: MarqueeProps) => (
    <AsyncBoundary
        componentName="Marquee"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyMarquee {...props} />
    </AsyncBoundary>
);

export default Marquee;
