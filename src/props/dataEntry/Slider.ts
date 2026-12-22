import React from "react";
import { AutoFocusProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { AntdComponentProps, ControlledValueProps, JSONValue, Placement } from "props/shared/antd";

export interface SliderProps extends AntdComponentProps, ControlledValueProps, AutoFocusProps, SemanticDOMProps {
    /** IDs of accessible descriptions for a handle, or one ID per range handle. */
    ariaDescribedByForHandle?: string | string[];
    /** Minimum value. */
    min?: number;
    /** Maximum value. */
    max?: number;
    /** Step value. */
    step?: number | null;
    /** Whether range selection is enabled. */
    range?:
        | boolean
        | {
              draggableTrack?: boolean;
              editable?: boolean;
              minCount?: number;
              maxCount?: number;
          };
    /** Whether to show dots. */
    dots?: boolean;
    /** Marks on the slider track. */
    marks?: Record<string | number, React.ReactNode | { style?: Record<string, JSONValue>; label?: React.ReactNode }>;
    /** Whether to show tooltip. */
    tooltip?: {
        open?: boolean;
        placement?: Placement;
        formatter?: FunctionProps;
        autoAdjustOverflow?: boolean;
        getPopupContainer?: FunctionProps;
    };
    /** Initial uncontrolled slider value. */
    defaultValue?: number | number[];
    /** Whether the slider is disabled. */
    disabled?: boolean | Array<boolean>;
    /** Whether the track between values is filled. */
    included?: boolean;
    /** Whether keyboard interaction is enabled. */
    keyboard?: boolean;
    /** Slider direction. */
    orientation?: "horizontal" | "vertical";
    /** Whether the slider direction is reversed. */
    reverse?: boolean;
    /** Whether the slider is vertical. */
    vertical?: boolean;
    /** Controlled slider value. */
    value?: number | number[];
    /** Value emitted when the current drag or keyboard interaction completes. */
    completeValue?: number | number[];
}
