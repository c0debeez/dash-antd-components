import React, { useCallback } from "react";
import { Button as AntdButton } from "antd";
import { ButtonProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";


/** Button */
const Button = ({
    children,
    autoInsertSpace = true,
    block = false,
    danger = false,
    disabled = false,
    ghost = false,
    href,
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
    const onClick = useCallback(() => {
        if (!disabled && setProps) {
            setProps({ n_clicks: n_clicks + 1 });
        }
    }, [disabled, n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <AntdButton
            onClick={onClick}
            autoInsertSpace={autoInsertSpace}
            block={block}
            danger={danger}
            disabled={disabled}
            ghost={ghost}
            href={href}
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
