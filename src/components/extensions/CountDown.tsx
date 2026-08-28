import React from "react";
import CountDownComponent from "../fragments/async/extensions/CountDown";
import { CountDownProps } from "props/count";

/** Countdown timer powered by react-countdown. */
const CountDown = (props: CountDownProps) => <CountDownComponent {...props} />;

export default CountDown;
