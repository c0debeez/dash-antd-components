import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface DescriptionsProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design colon configuration. */
    colon?: boolean;
    /** Ant Design column configuration. */
    column?: JSONValue;
    /** Ant Design extra configuration. */
    extra?: React.ReactNode;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Ant Design layout configuration. */
    layout?: "horizontal" | "vertical";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Title content. */
    title?: React.ReactNode;
}
