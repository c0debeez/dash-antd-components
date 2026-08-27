import React from "react";
import { CalendarProps } from "props/dataDisplay/Calendar";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCalendar = React.lazy(
    () => import(/* webpackChunkName: "async-picker" */ "../../fragments/async/dataDisplay/Calendar")
);

/** Calendar */
const Calendar = (props: CalendarProps) => (
    <AsyncBoundary
        componentName="Calendar"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCalendar {...props} />
    </AsyncBoundary>
);

export default Calendar;
