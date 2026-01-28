import { DashBaseProps } from "props/dash";
import React from "react";
import {
    FloatButtonClassNamesType,
    FloatButtonGroupTrigger,
    FloatButtonShape,
    FloatButtonType,
} from "antd/es/float-button/FloatButton";
import { ButtonColorType, ButtonHTMLType, ButtonShape, ButtonType, ButtonVariantType } from "antd/es/button";
import { SizeType } from "antd/es/config-provider/SizeContext";
import { CommonProps } from "props/common";
import { ButtonClassNamesType, ButtonStylesType } from "antd/es/button/Button";
import { BadgeProps } from "./badge";
import { GlobalToken } from "antd/es/theme/interface";

export interface ButtonStyleContext {
    token: GlobalToken;
    props: Partial<ButtonProps>;
}

export interface ButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set false to remove space between two Chinese characters. Default: true */
    autoInsertSpace?: boolean;
    /** Option to fit button width to its parent width. Default: false */
    block?: boolean;
    /** Customize class for each semantic structure inside the component. Supports object or function reference. */
    classNames?: ButtonClassNamesType;
    /** Set the button color. */
    color?: ButtonColorType;
    /** Set the danger status of button. Will follow color if provided. */
    danger?: boolean;
    /** If true, the button will be disabled.  */
    disabled?: boolean;
    /** Make background transparent and invert text and border colors. Default: false */
    ghost?: boolean;
    /** Redirect url of link button. */
    href?: string;
    /** Set the original html type of button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: ButtonHTMLType;
    /** Set the icon component of button. */
    icon?: React.ReactNode;
    /** Set the icon position. */
    iconPlacement?: "start" | "end";
    /** Set the loading status of button. */
    loading?: boolean | { delay?: number; icon?: React.ReactNode };
    /** Set the button shape. */
    shape?: ButtonShape;
    /** Set the button size. */
    size?: SizeType;
    /** Semantic DOM style. Supports object or function reference. */
    styles?: ButtonStylesType;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Set button type. Will follow variant & color if provided. */
    type?: ButtonType;
    /** Set the button variant. */
    variant?: ButtonVariantType;
    /** An integer that represents the number of times that this element has been clicked. */
    n_clicks?: number;
    /** Debounce property for the onClick event. If boolean true, uses default 300ms debounce time. If number, uses the provided number as debounce time in milliseconds. */
    debounce?: boolean | number;
}

export interface FloatButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The icon component of button */
    icon?: React.ReactNode;
    /** Customize class for each semantic structure inside the component. */
    classNames?: FloatButtonClassNamesType;
    /** Text and other */
    content?: React.ReactNode;
    /** The text show in the tooltip */
    tooltip?: React.ReactNode;
    /** Set button type */
    type?: FloatButtonType;
    /** Set button shape */
    shape?: FloatButtonShape;
    /** Customize inline style for each semantic structure inside the component. */
    // styles?: FloatButtonStylesType;
    /** Set the target of hyperlink */
    href?: string;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Set the original html type of button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: ButtonHTMLType;
    /** Attach Badge to FloatButton. Status and other props related are not supported */
    badge?: Omit<BadgeProps, "status" | "text" | "title" | "children">;
    /** An integer that represents the number of times that this element has been clicked */
    n_clicks?: number;
    /** Debounce property for the onClick event. If boolean true, uses default 300ms debounce time. If number, uses the provided number as debounce time in milliseconds. */
    debounce?: boolean | number;
}

export interface FloatButtonGroupProps extends FloatButtonProps {
    /** Whether the menu is visible or not, use it with trigger */
    open?: boolean;
    /** Customize close button icon */
    closeIcon?: React.ReactNode;
    /** Customize menu animation placement */
    placement?: "top" | "left" | "right" | "bottom";
    /** Set button shape of children */
    shape?: FloatButtonShape;
    /** Which action can trigger menu open/close */
    trigger?: FloatButtonGroupTrigger;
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
