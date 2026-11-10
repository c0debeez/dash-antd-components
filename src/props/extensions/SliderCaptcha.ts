import React from "react";
import { DashBaseProps } from "props/shared/dash";

/** Client-side slide confirmation, not a server-side security challenge. */
export interface SliderCaptchaProps extends DashBaseProps {
    /** Completed state. Set false to reset; this value is not an authentication credential. */
    value?: boolean;
    /** Disable pointer and keyboard interaction. */
    disabled?: boolean;
    /** Control size, inherited from ConfigProvider when omitted. */
    size?: "small" | "medium" | "large";
    /** Instruction shown before completion. */
    text?: string;
    /** Text shown after completion. */
    successText?: string;
    /** Custom handle content before completion. */
    icon?: React.ReactNode;
    /** Custom handle content after completion. */
    successIcon?: React.ReactNode;
    /** Number of successful user confirmations. Read-only. */
    n_success?: number;
    /** Duration of the latest successful interaction in milliseconds. Read-only. */
    duration?: number;
    /** Classes for the root, track, handle and text. */
    classNames?: { root?: string; track?: string; handle?: string; text?: string };
    /** Styles for the root, track, handle and text. */
    styles?: {
        root?: { [property: string]: string | number };
        track?: { [property: string]: string | number };
        handle?: { [property: string]: string | number };
        text?: { [property: string]: string | number };
    };
}
