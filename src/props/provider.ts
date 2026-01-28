// src/props/configProvider.ts
import { DashBaseProps } from "props/dash";
import React from "react";
import { SizeType } from "antd/es/config-provider/SizeContext";
import { DirectionType } from "antd/es/config-provider";

export interface ConfigProviderProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set antd component disabled state */
    componentDisabled?: boolean;
    /** Set antd component size */
    componentSize?: SizeType;
    /** Set Content Security Policy config */
    csp?: { nonce?: string };
    /** Set direction of layout. ltr or rtl */
    direction?: DirectionType;
    /** Set icon prefix className */
    iconPrefixCls?: string;
    /** Set prefix className */
    prefixCls?: string;
    /** Set popup container selector, uses querySelector to locate */
    popupContainerSelector?: string;
    /** Match dropdown width to select width. Default will set min-width */
    popupMatchSelectWidth?: boolean | number;
    /** Select-like component dropdown display logic */
    popupOverflow?: "viewport" | "scroll";
    /** Set global input component variant */
    variant?: "outlined" | "filled" | "borderless";
    /** Set false to disable virtual scroll */
    virtual?: boolean;
    /** Set warning config */
    warning?: { strict?: boolean };
}
