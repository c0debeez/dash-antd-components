import React from "react";
import { RadioProps } from "props/dataEntry/Radio";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRadio = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Radio")
);

/** Radio */
const Radio = (props: RadioProps) => (
    <AsyncBoundary
        componentName="Radio"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRadio {...props} />
    </AsyncBoundary>
);

export default Radio;
