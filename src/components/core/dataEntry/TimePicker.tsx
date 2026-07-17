import React from "react";
import { TimePickerProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTimePicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/TimePicker")
);

/** TimePicker */
const TimePicker = (props: TimePickerProps) => (
    <AsyncBoundary
        componentName="TimePicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTimePicker {...props} />
    </AsyncBoundary>
);

export default TimePicker;
