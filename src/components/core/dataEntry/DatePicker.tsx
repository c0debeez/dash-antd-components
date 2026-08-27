import React from "react";
import { DatePickerProps } from "props/dataEntry/DatePicker";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDatePicker = React.lazy(
    () => import(/* webpackChunkName: "async-picker" */ "../../fragments/async/dataEntry/DatePicker")
);

/** DatePicker */
const DatePicker = (props: DatePickerProps) => (
    <AsyncBoundary
        componentName="DatePicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDatePicker {...props} />
    </AsyncBoundary>
);

export default DatePicker;
