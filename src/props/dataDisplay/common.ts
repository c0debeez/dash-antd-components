import React from "react";
import { CommonProps, FunctionProps } from "props/shared/common";
import { DashBaseProps, PersistenceProps } from "props/shared/dash";

export type { FunctionProps } from "props/shared/common";

export type Key = string | number;

export type JSONValue = any; // eslint-disable-line @typescript-eslint/no-explicit-any

export type SemanticClassNames = Record<string, JSONValue> | FunctionProps;

export type SemanticStyles = Record<string, JSONValue> | FunctionProps;

export type Placement =
    | "top"
    | "topLeft"
    | "topRight"
    | "bottom"
    | "bottomLeft"
    | "bottomRight"
    | "left"
    | "leftTop"
    | "leftBottom"
    | "right"
    | "rightTop"
    | "rightBottom";

export interface DataDisplayBaseProps extends DashBaseProps, CommonProps {
    /** Component content. */
    children?: React.ReactNode;
    /** JSON-safe CSS style object. */
    style?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface OpenStateProps extends PersistenceProps {
    /** Controlled popup or overlay state. */
    open?: boolean;
}
