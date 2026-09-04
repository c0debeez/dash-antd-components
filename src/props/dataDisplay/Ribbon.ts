import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface RibbonProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design color configuration. */
    color?: string;
    /** Popup or overlay placement. */
    placement?: "start" | "end";
    /** Ant Design text configuration. */
    text?: React.ReactNode;
}
