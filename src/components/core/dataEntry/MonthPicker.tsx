import React from "react";
import { MonthPickerProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMonthPicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/MonthPicker")
);

/** DatePicker.MonthPicker */
const MonthPicker = (props: MonthPickerProps) => (
    <AsyncBoundary
        componentName="MonthPicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMonthPicker {...props} />
    </AsyncBoundary>
);

export default MonthPicker;
