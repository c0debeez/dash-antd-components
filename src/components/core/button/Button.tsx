import React, { useCallback } from "react";
import { Button as AntdButton } from "antd";
import { ButtonProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";
import { useLinkClickHandler } from "../../../utils/links";

/** Button */
const Button = ({
    children,
    autoInsertSpace = true,
    block = false,
    danger = false,
    disabled = false,
    ghost = false,
    href,
    target,
    htmlType = "button",
    iconPlacement,
    loading = false,
    shape = "default",
    size = "middle",
    type = "default",
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: ButtonProps) => {
    const shouldUseLinkNavigation = href && (!target || target === "_self");
    const handleLinkClick = useLinkClickHandler({
        href,
        target,
        refresh: false,
        disabled,
        setProps: shouldUseLinkNavigation ? setProps : undefined
    });

    const onClick = (e: React.MouseEvent) => {
        if (!disabled && setProps) {
            setProps({ n_clicks: n_clicks + 1 });
            if (shouldUseLinkNavigation) {
                handleLinkClick(e);
            }
        }
    };

    return (
        <AntdButton
            onClick={onClick}
            autoInsertSpace={autoInsertSpace}
            block={block}
            danger={danger}
            disabled={disabled}
            ghost={ghost}
            href={href}
            target={target}
            htmlType={htmlType}
            iconPlacement={iconPlacement}
            loading={loading}
            shape={shape}
            type={type}
            size={size}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdButton>
    );
};

export default Button;
