import React from "react";
import { BackTopProps } from "props/general/Button";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBackTop = React.lazy(() => import(/* webpackChunkName: "async-navigation" */ "../../fragments/BackTop"));

/** BackTop */
const BackTop = (props: BackTopProps) => (
    <AsyncBoundary
        componentName="BackTop"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyBackTop {...props} />
    </AsyncBoundary>
);

export default BackTop;
