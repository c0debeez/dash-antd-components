import React from "react";
import { CheckableTagGroupProps } from "props/dataDisplay/CheckableTagGroup";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCheckableTagGroup = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/CheckableTagGroup")
);

/** Single- or multiple-selection checkable tag group. */
const CheckableTagGroup = (props: CheckableTagGroupProps) => (
    <AsyncBoundary
        componentName="CheckableTagGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCheckableTagGroup {...props} />
    </AsyncBoundary>
);

export default CheckableTagGroup;
