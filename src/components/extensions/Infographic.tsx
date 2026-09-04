import React from "react";
import { InfographicProps } from "props/extensions/Infographic";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyInfographic = React.lazy(
    () => import(/* webpackChunkName: "async-infographic" */ "../fragments/async/extensions/Infographic")
);

/** Declarative AntV Infographic renderer with dedicated Dash lifecycle outputs. */
const Infographic = (props: InfographicProps) => (
    <AsyncBoundary
        componentName="Infographic"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInfographic {...props} />
    </AsyncBoundary>
);

export default Infographic;
