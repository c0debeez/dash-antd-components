import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface TimelineProps extends Omit<DataDisplayBaseProps, "children">, SemanticDOMProps {
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Ant Design mode configuration. */
    mode?: "start" | "alternate" | "end";
    /** Ant Design orientation configuration. */
    orientation?: "vertical" | "horizontal";
    /** Ant Design reverse configuration. */
    reverse?: boolean;
    /** Ant Design titleSpan configuration. */
    titleSpan?: number | string;
    /** Ant Design variant configuration. */
    variant?: "filled" | "outlined";
}
