import { DashBaseProps } from "props/dash";
import { CommonProps } from "props/common";
import React from "react";
import type { BadgeProps as AntdBadgeProps, RibbonProps as AntdRibbonProps } from "antd/es/badge";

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
    status?: AntdBadgeProps["status"];
    /** Customize Badge dot color */
    color?: AntdBadgeProps["color"];
    /** If status is set, text sets the display text of the status dot */
    text?: React.ReactNode;
    /** If count is set, size sets the size of badge */
    size?: "default" | "small";
    /** Set offset of the badge dot */
    offset?: [number | string, number | string];
    /** Text to show when hovering over the badge */
    title?: string;
    /** Semantic DOM class */
    classNames?: AntdBadgeProps["classNames"];
    /** Semantic DOM style */
    styles?: AntdBadgeProps["styles"];
}

export interface RibbonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Content inside the Ribbon */
    text?: React.ReactNode;
    /** Customize Ribbon color */
    color?: AntdRibbonProps["color"];
    /** The placement of the Ribbon, start and end follow text direction (RTL or LTR) */
    placement?: "start" | "end";
}
