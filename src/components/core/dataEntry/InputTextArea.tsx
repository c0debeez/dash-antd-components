import React from "react";
import { InputTextAreaProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputTextArea = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/InputTextArea")
);

/** Input.TextArea */
const InputTextArea = (props: InputTextAreaProps) => (
    <AsyncBoundary
        componentName="InputTextArea"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputTextArea {...props} />
    </AsyncBoundary>
);

export default InputTextArea;
