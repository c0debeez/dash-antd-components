import React from "react";
import StatisticTimerComponent from "../../StatisticTimer";
import { StatisticTimerProps } from "props/dataDisplay/StatisticTimer";

/** Count-up or countdown statistic timer. */
const StatisticTimer = (props: StatisticTimerProps) => <StatisticTimerComponent {...props} />;

export default StatisticTimer;
