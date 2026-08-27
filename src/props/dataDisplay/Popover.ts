import React from "react";
import { TooltipBaseProps } from "./Tooltip";

export interface PopoverProps extends TooltipBaseProps {
    /** Ant Design content configuration. */
    content?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
}
