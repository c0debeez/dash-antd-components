import React from "react";
import { LunarCalendarProps } from "props/extensions/LunarCalendar";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyLunarCalendar = React.lazy(
    () => import(/* webpackChunkName: "async-lunar-calendar" */ "../fragments/async/extensions/LunarCalendar")
);

/** Chinese lunar calendar powered by lunar-typescript. */
const LunarCalendar = (props: LunarCalendarProps) => (
    <AsyncBoundary
        componentName="LunarCalendar"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyLunarCalendar {...props} />
    </AsyncBoundary>
);

export default LunarCalendar;
