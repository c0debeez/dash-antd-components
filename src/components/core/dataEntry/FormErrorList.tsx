import React from "react";
import { FormErrorListProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFormErrorList = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/FormErrorList")
);

/** Form.ErrorList */
const FormErrorList = (props: FormErrorListProps) => (
    <AsyncBoundary
        componentName="FormErrorList"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFormErrorList {...props} />
    </AsyncBoundary>
);

export default FormErrorList;
