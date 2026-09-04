import React from "react";
import { RadioButtonProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRadioButton = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/RadioButton")
);

/** Radio.Button */
const RadioButton = (props: RadioButtonProps) => (
    <AsyncBoundary
        componentName="RadioButton"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRadioButton {...props} />
    </AsyncBoundary>
);

export default RadioButton;
