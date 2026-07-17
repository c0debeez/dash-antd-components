import React from "react";
import { WeekPickerProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyWeekPicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/WeekPicker")
);

/** DatePicker.WeekPicker */
const WeekPicker = (props: WeekPickerProps) => (
    <AsyncBoundary
        componentName="WeekPicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyWeekPicker {...props} />
    </AsyncBoundary>
);

export default WeekPicker;
