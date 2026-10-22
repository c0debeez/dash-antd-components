import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface DescriptionsProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Whether to display the border */
    bordered?: boolean;
    /** Change default props colon value of Descriptions.Item. Indicates whether the colon after the label is displayed */
    colon?: boolean;
    /** The number of DescriptionItems in a row, could be an object (like { xs: 8, sm: 16, md: 24}) or a number */
    column?: JSONValue;
    /** The action area of the description list, placed at the top-right */
    extra?: React.ReactNode;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Define description layout */
    layout?: "horizontal" | "vertical";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Title content. */
    title?: React.ReactNode;
}
