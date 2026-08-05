import React from "react";
import { TextAreaInputProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTextAreaInput = React.lazy(
    () => import(/* webpackChunkName: "async-input" */ "../../fragments/async/dataEntry/TextAreaInput")
);

/** Input.TextArea */
const TextAreaInput = (props: TextAreaInputProps) => (
    <AsyncBoundary
        componentName="TextAreaInput"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTextAreaInput {...props} />
    </AsyncBoundary>
);

export default TextAreaInput;
