import React from "react";
import { CheckboxProps } from "props/dataEntry/Checkbox";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCheckbox = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/Checkbox")
);

/** Checkbox */
const Checkbox = (props: CheckboxProps) => (
    <AsyncBoundary
        componentName="Checkbox"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCheckbox {...props} />
    </AsyncBoundary>
);

export default Checkbox;
