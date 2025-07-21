import { DashBaseProps } from "props/dash";
import { CommonProps } from "props/common";
import React from "react";
import type { PresetColorType, PresetStatusColorType } from "antd/es/_util/colors";
import type { LiteralUnion } from "antd/es/_util/type";
import type { PresetColorKey } from "antd/es/theme/internal";

export interface BadgeProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Number to show in badge */
    count?: React.ReactNode;
    /** Whether to show badge when count is zero */
    showZero?: boolean;
    /** Max count to show */
    overflowCount?: number;
    /** Whether to show red dot without number */
    dot?: boolean;
    /** Set the prefixCls of scrollNumber. */
    scrollNumberPrefixCls?: string;
    /** Set Badge as a status dot */
    status?: PresetStatusColorType;
    /** Customize Badge dot color */
    color?: LiteralUnion<PresetColorKey>;
    /** If status is set, text sets the display text of the status dot */
    text?: React.ReactNode;
    /** If count is set, size sets the size of badge */
    size?: "default" | "small";
    /** Set offset of the badge dot */
    offset?: [number | string, number | string];
    /** Text to show when hovering over the badge */
    title?: string;
    /** Semantic DOM class */
    classNames?: {
        /** root element className */
        root?: string;
        /** indicator element className */
        indicator?: string;
    };
    /** Semantic DOM style */
    styles?: {
        /** root element style */
        root?: React.CSSProperties;
        /** indicator element style */
        indicator?: React.CSSProperties;
    };
}

export interface RibbonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Content inside the Ribbon */
    text?: React.ReactNode;
    /** Customize Ribbon color */
    color?: LiteralUnion<PresetColorType>;
    /** The placement of the Ribbon, start and end follow text direction (RTL or LTR) */
    placement?: "start" | "end";
}
