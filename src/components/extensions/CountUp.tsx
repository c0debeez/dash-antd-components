import React from "react";
import CountUpComponent from "../fragments/async/extensions/CountUp";
import { CountUpProps } from "props/count";

/** Animated number powered by react-countup. */
const CountUp = (props: CountUpProps) => <CountUpComponent {...props} />;

export default CountUp;
