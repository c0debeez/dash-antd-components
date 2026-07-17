import React from "react";
import { QuarterPickerProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyQuarterPicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/QuarterPicker")
);

/** DatePicker.QuarterPicker */
const QuarterPicker = (props: QuarterPickerProps) => (
    <AsyncBoundary
        componentName="QuarterPicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyQuarterPicker {...props} />
    </AsyncBoundary>
);

export default QuarterPicker;
