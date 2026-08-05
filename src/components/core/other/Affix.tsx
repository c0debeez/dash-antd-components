import React from "react";
import { AffixProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAffix = React.lazy(() => import(/* webpackChunkName: "async-layout" */ "../../fragments/Affix"));

/** Affix */
const Affix = (props: AffixProps) => (
    <AsyncBoundary
        componentName="Affix"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAffix {...props} />
    </AsyncBoundary>
);

export default Affix;
