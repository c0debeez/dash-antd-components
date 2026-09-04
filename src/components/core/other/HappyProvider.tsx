import React from "react";
import { HappyProviderProps } from "props/other";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyHappyProvider = React.lazy(
    () => import(/* webpackChunkName: "async-other" */ "../../fragments/HappyProvider")
);

/** HappyProvider */
const HappyProvider = (props: HappyProviderProps) => (
    <AsyncBoundary
        componentName="HappyProvider"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyHappyProvider {...props} />
    </AsyncBoundary>
);

export default HappyProvider;
