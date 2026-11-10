import React from "react";
import { FormListProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFormList = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/FormList")
);

/** Form.List using a named browser-side render function. */
const FormList = (props: FormListProps) => (
    <AsyncBoundary
        componentName="FormList"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFormList {...props} />
    </AsyncBoundary>
);

export default FormList;
