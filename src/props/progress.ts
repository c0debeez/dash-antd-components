import React from "react";
import { DashBaseProps } from "./dash";

export interface NavigationProgressProps extends DashBaseProps {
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
    /** listenPropsMode */
    listenPropsMode?: "default" | "exclude" | "include";
    /** excludeProps */
    excludeProps?: string[];
    /** includeProps */
    includeProps?: string[];
    /** debug */
    debug?: boolean;
    /** color */
    color?: string;
    /** zIndex */
    zIndex?: number;
}
