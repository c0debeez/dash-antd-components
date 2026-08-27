import React from "react";
import { SelectProps } from "props/dataEntry/Select";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySelect = React.lazy(
    () => import(/* webpackChunkName: "async-select" */ "../../fragments/async/dataEntry/Select")
);

/** Select */
const Select = (props: SelectProps) => (
    <AsyncBoundary
        componentName="Select"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySelect {...props} />
    </AsyncBoundary>
);

export default Select;
