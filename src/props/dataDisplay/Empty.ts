import React from "react";
import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface EmptyProps extends DataDisplayBaseProps, ChildrenProps, SemanticDOMProps {
    /** Description content. */
    description?: React.ReactNode | false;
    /** ReactNode, image URL, or the aliases "default" and "simple". */
    image?: React.ReactNode | string;
}
