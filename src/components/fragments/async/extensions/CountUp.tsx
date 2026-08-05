import React from "react";
import CountUpComponent from "../../CountUp";
import { CountUpProps } from "props/count";

/** Animated number. */
const CountUp = (props: CountUpProps) => <CountUpComponent {...props} />;

export default CountUp;
