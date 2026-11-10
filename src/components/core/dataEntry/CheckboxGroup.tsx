import React from "react";
import { CheckboxGroupProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCheckboxGroup = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/CheckboxGroup")
);

/** Checkbox.Group */
const CheckboxGroup = (props: CheckboxGroupProps) => (
    <AsyncBoundary
        componentName="CheckboxGroup"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCheckboxGroup {...props} />
    </AsyncBoundary>
);

export default CheckboxGroup;
