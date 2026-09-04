import React from "react";
import CountUpComponent from "../../CountUp";
import { CountUpProps } from "props/extensions/Count";

/** Animated number. */
const CountUp = (props: CountUpProps) => <CountUpComponent {...props} />;

export default CountUp;
