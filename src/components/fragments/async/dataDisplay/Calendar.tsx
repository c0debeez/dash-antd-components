import React from "react";
import { CalendarProps } from "props/dataDisplay/Calendar";

import CalendarComponent from "../../Calendar";

/** Calendar */
const Calendar = (props: CalendarProps) => <CalendarComponent {...props} />;

export default Calendar;
