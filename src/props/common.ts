import React from "react";

export interface CommonProps {
    /** Whether the component should receive focus when mounted. Default: false */
    autoFocus?: boolean;
    /** Set the prefixCls of component. */
    prefixCls?: string;
    /** Set the root class name of component. */
    rootClassName?: string;
}

/** JSON-safe Function Props configuration for a clientside function registered by the Dash app. */
export interface FunctionProps {
    /** Own-property function path below window.dashAntdFunctions. */
    function: string;
    /** JSON-safe options passed to the function. */
    options?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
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
