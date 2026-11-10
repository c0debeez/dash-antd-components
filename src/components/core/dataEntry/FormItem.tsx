import React from "react";
import { FormItemProps } from "props/dataEntry/FormItem";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFormItem = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/FormItem")
);

/** FormItem */
const FormItem = (props: FormItemProps) => (
    <AsyncBoundary
        componentName="FormItem"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFormItem {...props} />
    </AsyncBoundary>
);

export default FormItem;
