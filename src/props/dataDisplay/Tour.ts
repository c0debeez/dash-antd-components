import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, OpenStateProps, Placement } from "./common";

export interface TourProps extends DataDisplayBaseProps, OpenStateProps, PersistenceProps, SemanticDOMProps {
    /** Ant Design actionsRender configuration. */
    actionsRender?: FunctionProps;
    /** Ant Design arrow configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Ant Design closeIcon configuration. */
    closeIcon?: React.ReactNode;
    /** Controlled current index. */
    current?: number;
    /** Ant Design disabledInteraction configuration. */
    disabledInteraction?: boolean;
    /** Ant Design gap configuration. */
    gap?: { offset?: number | number[]; radius?: number };
    /** Named function that returns the popup container. */
    getPopupContainer?: FunctionProps;
    /** Ant Design indicatorsRender configuration. */
    indicatorsRender?: FunctionProps;
    /** Ant Design keyboard configuration. */
    keyboard?: boolean;
    /** Ant Design mask configuration. */
    mask?: boolean | Record<string, JSONValue>;
    /** Popup or overlay placement. */
    placement?: Placement | "center";
    /** Ant Design scrollIntoViewOptions configuration. */
    scrollIntoViewOptions?: boolean | Record<string, JSONValue>;
    /** Ant Design steps configuration. */
    steps?: Array<Record<string, JSONValue>>;
    /** Component type. */
    type?: "default" | "primary";
    /** Ant Design zIndex configuration. */
    zIndex?: number;
    /** Number of times the tour was closed before completion. Read-only. */
    n_close?: number;
    /** Number of times the tour completed. Read-only. */
    n_finish?: number;
}
