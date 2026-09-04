import React from "react";
import CountDownComponent from "../../CountDown";
import { CountDownProps } from "props/extensions/Count";

/** Countdown timer. */
const CountDown = (props: CountDownProps) => <CountDownComponent {...props} />;

export default CountDown;
