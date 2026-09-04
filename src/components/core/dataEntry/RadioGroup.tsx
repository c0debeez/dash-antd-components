import React from "react";
import { RadioGroupProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRadioGroup = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/RadioGroup")
);

/** Radio.Group */
const RadioGroup = (props: RadioGroupProps) => (
    <AsyncBoundary
        componentName="RadioGroup"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRadioGroup {...props} />
    </AsyncBoundary>
);

export default RadioGroup;
