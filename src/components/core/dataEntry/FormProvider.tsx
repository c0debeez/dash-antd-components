import React from "react";
import { FormProviderProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyFormProvider = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/FormProvider")
);

/** Form.Provider */
const FormProvider = (props: FormProviderProps) => (
    <AsyncBoundary
        componentName="FormProvider"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyFormProvider {...props} />
    </AsyncBoundary>
);

export default FormProvider;
