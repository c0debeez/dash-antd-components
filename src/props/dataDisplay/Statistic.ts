import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface StatisticProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** The decimal separator */
    decimalSeparator?: string;
    /** Customize value display logic */
    formatter?: FunctionProps;
    /** Group separator */
    groupSeparator?: string;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** The precision of input value */
    precision?: number;
    /** The prefix node of value */
    prefix?: React.ReactNode;
    /** The suffix node of value */
    suffix?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
    /** Displayed value. Accepts a number, string, or Dash component. */
    value?: React.ReactNode;
    /** Named function for rendering the statistic value */
    valueRender?: FunctionProps;
}
