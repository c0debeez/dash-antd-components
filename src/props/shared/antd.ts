/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { CommonProps, JSONValue } from "props/shared/common";
import { DashBaseProps, PersistenceProps } from "props/shared/dash";

export type { JSONValue } from "props/shared/common";
export type Size = "small" | "medium" | "middle" | "large";
export type Placement =
    | "top"
    | "left"
    | "right"
    | "bottom"
    | "topLeft"
    | "topRight"
    | "bottomLeft"
    | "bottomRight"
    | "leftTop"
    | "leftBottom"
    | "rightTop"
    | "rightBottom";

export type AntdComponentProps = DashBaseProps & CommonProps;

export interface ControlledValueProps extends PersistenceProps {
    /** Current value of the component. */
    value?: JSONValue;
}

export interface OpenStateProps extends PersistenceProps {
    /** Whether the component is open. */
    open?: boolean;
}

export interface OptionsProps {
    /** Data options used by option-based components. */
    options?: any;
}

export interface ItemsProps {
    /** Item definitions used by item-based components. */
    items?: any;
}

export interface ClosableConfig {
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Whether the close button is disabled. */
    disabled?: boolean;
    /** Accessible label for the close button. */
    "aria-label"?: string;
}

export interface DrawerClosableConfig extends ClosableConfig {
    /** Placement of the close button. */
    placement?: "start" | "end";
}

export interface MaskConfig {
    /** Whether the mask is rendered. */
    enabled?: boolean;
    /** Whether the mask uses the blur treatment. */
    blur?: boolean;
    /** Whether clicking the mask closes the overlay. */
    closable?: boolean;
}

export interface FocusableConfig {
    /** Whether focus is trapped inside the overlay. */
    trap?: boolean;
    /** Whether focus returns to the trigger after the overlay closes. */
    focusTriggerAfterClose?: boolean;
}
