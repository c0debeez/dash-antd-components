import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface CardMetaProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design avatar configuration. */
    avatar?: React.ReactNode;
    /** Description content. */
    description?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
}
