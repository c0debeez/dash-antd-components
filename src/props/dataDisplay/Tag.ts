import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface TagProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design closeIcon configuration. */
    closeIcon?: React.ReactNode;
    /** Ant Design closable configuration. */
    closable?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design href configuration. */
    href?: string;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Ant Design target configuration. */
    target?: string;
    /** Ant Design variant configuration. */
    variant?: "filled" | "solid" | "outlined";
    /** Number of times the tag was closed. Read-only. */
    n_close?: number;
}
