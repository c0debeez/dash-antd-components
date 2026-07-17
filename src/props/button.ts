import { DashBaseProps } from "props/dash";
import React from "react";
import type {
    ButtonProps as AntdButtonProps,
    FloatButtonProps as AntdFloatButtonProps,
    FloatButtonGroupProps as AntdFloatButtonGroupProps,
} from "antd";
import { CommonProps } from "props/common";

export interface FunctionReference {
    /** Function name under window.dashAntdFunctions, for example "button.safeNotify". */
    function: string;
    /** JSON-safe options passed to the JavaScript function. */
    options?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface FloatButtonBadgeProps {
    /** Number or content to show in the badge. */
    count?: React.ReactNode;
    /** Whether to show the badge when count is zero. */
    showZero?: boolean;
    /** Maximum count to display before using the overflow suffix. */
    overflowCount?: number;
    /** Whether to show a dot instead of the count. */
    dot?: boolean;
    /** Badge color. */
    color?: string;
    /** Badge size. */
    size?: "default" | "small";
    /** Badge offset as [horizontal, vertical]. */
    offset?: [number | string, number | string];
    /** Scroll number prefix class. */
    scrollNumberPrefixCls?: string;
    /** Semantic DOM class names for the badge. */
    classNames?: Record<string, string>;
    /** Semantic DOM styles for the badge. */
    styles?: Record<string, Record<string, unknown>>;
}

export interface ButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set false to remove space between two Chinese characters. Default: true */
    autoInsertSpace?: boolean;
    /** Option to fit button width to its parent width. Default: false */
    block?: boolean;
    /** Customize class for each semantic structure inside the component. Supports object or function reference. */
    classNames?: AntdButtonProps["classNames"];
    /** Set the button color. */
    color?: AntdButtonProps["color"];
    /** Set the danger status of button. Will follow color if provided. */
    danger?: boolean;
    /** If true, the button will be disabled.  */
    disabled?: boolean;
    /** Make background transparent and invert text and border colors. Default: false */
    ghost?: boolean;
    /** Redirect url of link button. */
    href?: string;
    /** Set the original html type of button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: AntdButtonProps["htmlType"];
    /** Set the icon component of button. */
    icon?: React.ReactNode;
    /** Set the icon position. */
    iconPlacement?: "start" | "end";
    /** Deprecated. Set the icon position of button, please use iconPlacement instead. */
    iconPosition?: "start" | "end";
    /** Set the loading status of button. */
    loading?: boolean | { delay?: number; icon?: React.ReactNode };
    /** Set the button shape. */
    shape?: AntdButtonProps["shape"];
    /** Set the button size. */
    size?: AntdButtonProps["size"];
    /** Semantic DOM style. Supports object or function reference. */
    styles?: AntdButtonProps["styles"];
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Set button type. Will follow variant & color if provided. */
    type?: AntdButtonProps["type"];
    /** Set the button variant. */
    variant?: AntdButtonProps["variant"];
    /** An integer that represents the number of times that this element has been clicked. */
    n_clicks?: number;
    /** Debounce property for the onClick event. If boolean true, uses default 300ms debounce time. If number, uses the provided number as debounce time in milliseconds. */
    debounce?: boolean | number;
    /** Named JavaScript function reference for the click event. The function is resolved from window.dashAntdFunctions and receives (payload, options, context). */
    onClick?: FunctionReference;
}

export interface FloatButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The icon component of button */
    icon?: React.ReactNode;
    /** Customize class for each semantic structure inside the component. */
    classNames?: AntdFloatButtonProps["classNames"];
    /** Text and other */
    content?: React.ReactNode;
    /** Deprecated. Please use content instead. */
    description?: React.ReactNode;
    /** The text show in the tooltip */
    tooltip?: React.ReactNode;
    /** Set button type */
    type?: AntdFloatButtonProps["type"];
    /** Set button shape */
    shape?: AntdFloatButtonProps["shape"];
    /** Customize inline style for each semantic structure inside the component. */
    styles?: AntdFloatButtonProps["styles"];
    /** Set the target of hyperlink */
    href?: string;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Set the original html type of button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: AntdButtonProps["htmlType"];
    /** Whether the button is disabled */
    disabled?: boolean;
    /** Attach Badge to FloatButton. Status and other props related are not supported */
    badge?: FloatButtonBadgeProps;
    /** An integer that represents the number of times that this element has been clicked */
    n_clicks?: number;
}

export interface FloatButtonGroupProps extends FloatButtonProps {
    /** Whether the menu is visible or not, use it with trigger */
    open?: boolean;
    /** Customize close button icon */
    closeIcon?: React.ReactNode;
    /** Customize menu animation placement */
    placement?: "top" | "left" | "right" | "bottom";
    /** Set button shape of children */
    shape?: AntdFloatButtonProps["shape"];
    /** Which action can trigger menu open/close */
    trigger?: AntdFloatButtonGroupProps["trigger"];
}

export interface BackTopProps extends Omit<FloatButtonProps, "target">, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The BackTop button will not show until the scroll height reaches this value */
    visibilityHeight?: number;
    /** Specifies the scrollable area dom node, use querySelector to locate instead. */
    target?: string;
    /** Time to return to top（ms）*/
    duration?: number;
}
