import React from "react";
import { FormProps } from "props/dataEntry/Form";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyForm = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/Form")
);

/** Form */
const Form = (props: FormProps) => (
    <AsyncBoundary componentName="Form" group="data-entry" componentProps={props as unknown as Record<string, unknown>}>
        <LazyForm {...props} />
    </AsyncBoundary>
);

export default Form;
