import React from "react";
import ChartImpl from "../../Chart";
import { ChartProps } from "props/chart";

/** Async forwarding entry for Chart. */
const Chart = (props: ChartProps) => <ChartImpl {...props} />;

export default Chart;
