import React from "react";
import { YearPickerProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyYearPicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/YearPicker")
);

/** DatePicker.YearPicker */
const YearPicker = (props: YearPickerProps) => (
    <AsyncBoundary
        componentName="YearPicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyYearPicker {...props} />
    </AsyncBoundary>
);

export default YearPicker;
