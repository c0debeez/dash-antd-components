import React from "react";
import { CountUpProps } from "props/extensions/Count";
import CountUpRuntime from "../fragments/CountUp";

/** Animated number powered by react-countup. */
const CountUp = (props: CountUpProps) => <CountUpRuntime {...props} />;

export default CountUp;
