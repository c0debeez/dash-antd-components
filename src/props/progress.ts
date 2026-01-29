import React from "react";
import { DashBaseProps } from "props/dash";

export interface NProgressProps extends DashBaseProps {
    /** The children of the component */
    children: React.ReactNode;
    /** minimum percentage */
    minimum?: number;
    /** easing */
    easing?: string;
    /** speed */
    speed?: number;
    /** showSpinner */
    showSpinner?: boolean;
    /** spinning */
    spinning?: boolean;
    /** trickle speed */
    trickleSpeed?: number;
    /** parent node or selector */
    parent?: string;
    /** color */
    color?: string;
    /** zIndex */
    zIndex?: number;
}
