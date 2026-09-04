import React from "react";
import { AffixProps } from "props/other";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAffix = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../../fragments/Affix"));

/** Affix */
const Affix = (props: AffixProps) => (
    <AsyncBoundary componentName="Affix" group="other" componentProps={props as unknown as Record<string, unknown>}>
        <LazyAffix {...props} />
    </AsyncBoundary>
);

export default Affix;
