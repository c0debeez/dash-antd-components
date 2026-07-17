import React from "react";
import { FormProviderProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFormProvider = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/FormProvider")
);

/** Form.Provider */
const FormProvider = (props: FormProviderProps) => (
    <AsyncBoundary
        componentName="FormProvider"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyFormProvider {...props} />
    </AsyncBoundary>
);

export default FormProvider;
