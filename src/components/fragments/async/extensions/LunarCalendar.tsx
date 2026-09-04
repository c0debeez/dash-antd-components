import React from "react";
import { LunarCalendarProps } from "props/extensions/LunarCalendar";
import LunarCalendarComponent from "../../LunarCalendar";

/** Chinese lunar calendar. */
const LunarCalendar = (props: LunarCalendarProps) => <LunarCalendarComponent {...props} />;

export default LunarCalendar;
