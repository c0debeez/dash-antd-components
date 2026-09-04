import React from "react";
import { TimeRangePickerProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTimeRangePicker = React.lazy(
    () => import(/* webpackChunkName: "async-picker" */ "../../fragments/async/dataEntry/TimeRangePicker")
);

/** TimePicker.RangePicker */
const TimeRangePicker = (props: TimeRangePickerProps) => (
    <AsyncBoundary
        componentName="TimeRangePicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTimeRangePicker {...props} />
    </AsyncBoundary>
);

export default TimeRangePicker;
