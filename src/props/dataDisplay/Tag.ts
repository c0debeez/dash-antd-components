import React from "react";
import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface TagProps extends DataDisplayBaseProps, ChildrenProps, SemanticDOMProps {
    /** Custom close icon. 5.7.0: close button will be hidden when setting to null or false */
    closeIcon?: React.ReactNode;
    /** Whether the tag shows a close button */
    closable?: boolean;
    /** Color of the Tag */
    color?: string;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** The address to jump when clicking, when this property is specified, the tag component will be rendered as an  tag */
    href?: string;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Same as target attribute of a, works when href is specified */
    target?: string;
    /** Variant of the tag */
    variant?: "filled" | "solid" | "outlined";
    /** Number of times the tag was closed. Read-only. */
    n_close?: number;
}
