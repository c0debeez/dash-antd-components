import React from "react";
import CountDownComponent from "../../CountDown";
import { CountDownProps } from "props/count";

/** Countdown timer. */
const CountDown = (props: CountDownProps) => <CountDownComponent {...props} />;

export default CountDown;
