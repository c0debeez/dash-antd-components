import React from "react";
import { BackTopProps } from "props/button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBackTop = React.lazy(() => import(/* webpackChunkName: "async-floating" */ "../../fragments/BackTop"));

/** BackTop */
const BackTop = (props: BackTopProps) => (
    <AsyncBoundary
        componentName="BackTop"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyBackTop {...props} />
    </AsyncBoundary>
);

export default BackTop;
