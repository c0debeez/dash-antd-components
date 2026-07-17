import React from "react";
import { DescriptionsProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDescriptions = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Descriptions")
);

/** Descriptions */
const Descriptions = (props: DescriptionsProps) => (
    <AsyncBoundary
        componentName="Descriptions"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDescriptions {...props} />
    </AsyncBoundary>
);

export default Descriptions;
