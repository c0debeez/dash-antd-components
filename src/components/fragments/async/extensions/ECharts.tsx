import React from "react";
import EChartsImpl from "../../ECharts";
import { EChartsProps } from "props/echarts";

/** Async forwarding entry for ECharts. */
const ECharts = (props: EChartsProps) => <EChartsImpl {...props} />;

export default ECharts;
