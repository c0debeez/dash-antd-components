import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface StatisticProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design decimalSeparator configuration. */
    decimalSeparator?: string;
    /** Ant Design formatter configuration. */
    formatter?: FunctionProps;
    /** Ant Design groupSeparator configuration. */
    groupSeparator?: string;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** Ant Design precision configuration. */
    precision?: number;
    /** Ant Design prefix configuration. */
    prefix?: React.ReactNode;
    /** Ant Design suffix configuration. */
    suffix?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
    /** Displayed value. Accepts a number, string, or Dash component. */
    value?: React.ReactNode;
    /** Ant Design valueRender configuration. */
    valueRender?: FunctionProps;
}
