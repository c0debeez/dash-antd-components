/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { AutoFocusProps, DisabledProps } from "props/shared/common";
import { AntdComponentProps, ControlledValueProps, JSONValue } from "props/shared/antd";

export interface RateProps extends AntdComponentProps, ControlledValueProps, DisabledProps, AutoFocusProps {
    /** Star count. */
    count?: number;
    /** Whether half star selection is allowed. */
    allowHalf?: boolean;
    /** Whether clearing is allowed. */
    allowClear?: boolean;
    /** Custom character. */
    character?: React.ReactNode;
    /** Named function reference used to render each character. */
    characterRender?: any;
    /** Initial uncontrolled rating value. */
    defaultValue?: number;
    /** Whether keyboard interaction is enabled. */
    keyboard?: boolean;
    /** Tooltip text for each rating character. */
    tooltips?: Array<string | Record<string, JSONValue>>;
    /** Rate control size. */
    size?: "small" | "medium" | "large";
    /** Value currently hovered by the pointer. */
    hoverValue?: number;
    /** Number of blur events. */
    n_blur?: number;
}
