import React from "react";
import { InputNumberProps } from "props/dataEntry/InputNumber";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputNumber = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/InputNumber")
);

/** InputNumber */
const InputNumber = (props: InputNumberProps) => (
    <AsyncBoundary
        componentName="InputNumber"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputNumber {...props} />
    </AsyncBoundary>
);

export default InputNumber;
