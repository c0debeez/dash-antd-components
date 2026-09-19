import React from "react";
import ChartImpl from "../../Chart";
import { ChartProps } from "props/extensions/Chart";

/** Async forwarding entry for G2. */
const Chart = (props: ChartProps) => <ChartImpl {...props} />;

export default Chart;
