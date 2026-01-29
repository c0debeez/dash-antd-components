import { DashBaseProps } from "props/dash";
import React from "react";

export interface FragmentProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** theme tokens */
    token?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
}
