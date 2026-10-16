import React from "react";
import { CountDownProps } from "props/extensions/Count";
import CountDownRuntime from "../fragments/CountDown";

/** Countdown timer powered by react-countdown. */
const CountDown = (props: CountDownProps) => <CountDownRuntime {...props} />;

export default CountDown;
