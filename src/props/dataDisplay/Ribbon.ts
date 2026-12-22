import React from "react";
import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface RibbonProps extends DataDisplayBaseProps, ChildrenProps, SemanticDOMProps {
    /** Customize Ribbon color */
    color?: string;
    /** Popup or overlay placement. */
    placement?: "start" | "end";
    /** Content inside the Ribbon */
    text?: React.ReactNode;
}
