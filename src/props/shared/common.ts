import React from "react";

export type JSONValue = any; // eslint-disable-line @typescript-eslint/no-explicit-any

export interface CommonProps {
    /** Set the prefixCls of component. */
    prefixCls?: string;
    /** Set the root class name of component. */
    rootClassName?: string;
}

export interface ChildrenProps {
    /** The children of this component. */
    children?: React.ReactNode;
}

export interface DisabledProps {
    /** Whether the component is disabled. */
    disabled?: boolean;
}

export interface AutoFocusProps {
    /** Whether the component should receive focus when mounted. Default: false */
    autoFocus?: boolean;
}

/** JSON-safe Function Props configuration for a clientside function registered by the Dash app. */
export interface FunctionProps {
    /** Own-property function path below window.dashAntdFunctions. */
    function: string;
    /** JSON-safe options passed to the function. */
    options?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface AllowClearConfig {
    /** Custom clear button icon. */
    clearIcon?: React.ReactNode;
    /** Hide the clear button. */
    disabled?: boolean;
    /** Clear button tab order. */
    tabIndex?: number;
}

export interface AccessibleAllowClearConfig extends AllowClearConfig {
    /** Accessible name for the clear button. */
    label?: string;
}

/** Named React factories for picker panels and controls. */
export interface PickerComponents {
    date?: FunctionProps;
    datetime?: FunctionProps;
    week?: FunctionProps;
    month?: FunctionProps;
    quarter?: FunctionProps;
    year?: FunctionProps;
    decade?: FunctionProps;
    time?: FunctionProps;
    input?: FunctionProps | string;
    /** Legacy confirmation button factory. Prefer okButton. */
    button?: FunctionProps | string;
    nowButton?: FunctionProps | string;
    okButton?: FunctionProps | string;
}

/** Dash-serializable content accepted by component-valued render props. */
export type DashNode =
    | React.ReactElement
    | Array<React.ReactElement | string | number | boolean | null>
    | string
    | number
    | boolean
    | null;

/** JSON-safe Semantic DOM customization supported by Ant Design components. */
export interface SemanticDOMProps {
    /** Semantic DOM class names, supplied as an object or named function reference. */
    classNames?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM inline styles, supplied as an object or named function reference. */
    styles?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export type InvalidHtmlProps =
    | "dangerouslySetInnerHTML"
    | "defaultChecked"
    | "defaultValue"
    | "suppressContentEditableWarning"
    | "suppressHydrationWarning"
    | "ref"
    | "key"
    | "async";

export type EventsProps = keyof Omit<React.DOMAttributes<any>, "children">; // eslint-disable-line @typescript-eslint/no-explicit-any
export type AriaProps = keyof React.AriaAttributes;
export type HtmlOmittedProps = InvalidHtmlProps | EventsProps | AriaProps;
export type HTMLAttributes = Omit<React.HTMLAttributes<HTMLElement>, HtmlOmittedProps>;
