import React from "react";
import { TooltipBaseProps } from "./Tooltip";

export interface PopoverProps extends TooltipBaseProps {
    /** Content displayed in the popover */
    content?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
}
