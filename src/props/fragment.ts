import { DashBaseProps } from "./dash";
import React from "react";

export interface FragmentProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Content inside the Ribbon */
    text?: React.ReactNode;
    /** theme tokens */
    token?:  Record<string, any>;
}
