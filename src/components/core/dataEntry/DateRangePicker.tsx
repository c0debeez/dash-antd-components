import React from "react";
import { DateRangePickerProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDateRangePicker = React.lazy(
    () => import(/* webpackChunkName: "async-picker" */ "../../fragments/async/dataEntry/DateRangePicker")
);

/** DatePicker.RangePicker */
const DateRangePicker = (props: DateRangePickerProps) => (
    <AsyncBoundary
        componentName="DateRangePicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDateRangePicker {...props} />
    </AsyncBoundary>
);

export default DateRangePicker;
