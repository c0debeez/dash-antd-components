import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface TimelineProps extends Omit<DataDisplayBaseProps, "children">, SemanticDOMProps {
    /** Component item definitions. */
    items?: Array<{
        key?: string | number;
        title?: React.ReactNode;
        content?: React.ReactNode;
        icon?: React.ReactNode;
        color?: string;
        loading?: boolean;
        placement?: "start" | "end";
        className?: string;
        style?: Record<string, JSONValue>;
        classNames?: Record<string, string>;
        styles?: Record<string, Record<string, JSONValue>>;
    }>;
    /** By sending alternate the timeline will distribute the nodes to the left and right */
    mode?: "start" | "alternate" | "end";
    /** Set the direction of the timeline */
    orientation?: "vertical" | "horizontal";
    /** Whether reverse nodes or not */
    reverse?: boolean;
    /** Set the title span space. It is the distance to the center of the dot <InlinePopover previewURL="https://mdn.alipayobjects.com/huamei_7uahnr/afts/img/A*1NJISa7bpqgAAAAAR5AAAAgAerJ8AQ/original"></InlinePopover> */
    titleSpan?: number | string;
    /** Config style variant */
    variant?: "filled" | "outlined";
}
