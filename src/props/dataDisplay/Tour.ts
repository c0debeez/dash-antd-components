import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, OpenStateProps, Placement } from "./common";

export interface TourProps extends DataDisplayBaseProps, OpenStateProps, PersistenceProps, SemanticDOMProps {
    /** custom action */
    actionsRender?: FunctionProps;
    /** Whether to show the arrow, including the configuration whether to point to the center of the element */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Customize close icon */
    closeIcon?: React.ReactNode;
    /** Controlled current index. */
    current?: number;
    /** Disable interaction on highlighted area. */
    disabledInteraction?: boolean;
    /** Control the radius of the highlighted area and the offset between highlighted area and the element. */
    gap?: { offset?: number | number[]; radius?: number };
    /** Named function that returns the popup container. */
    getPopupContainer?: FunctionProps;
    /** custom indicator */
    indicatorsRender?: FunctionProps;
    /** Whether to enable keyboard shortcuts */
    keyboard?: boolean;
    /** Whether to enable masking, change mask style and fill color by pass custom props */
    mask?: boolean | Record<string, JSONValue>;
    /** Popup or overlay placement. */
    placement?: Placement | "center";
    /** support pass custom scrollIntoView options */
    scrollIntoViewOptions?: boolean | Record<string, JSONValue>;
    /** Tour step definitions */
    steps?: Array<Record<string, JSONValue>>;
    /** Component type. */
    type?: "default" | "primary";
    /** Tour's zIndex */
    zIndex?: number;
    /** Number of times the tour was closed before completion. Read-only. */
    n_close?: number;
    /** Number of times the tour completed. Read-only. */
    n_finish?: number;
}
