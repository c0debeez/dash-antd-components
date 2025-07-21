import React, { useCallback } from "react";
import { Button as AntdButton } from "antd";
import { ButtonProps } from "props/button";

/**
 * Button
 */
const Button = (props: ButtonProps) => {
    const {
        children,
        autoInsertSpace,
        block,
        danger,
        disabled,
        ghost,
        href,
        htmlType,
        iconPosition,
        loading,
        shape,
        size,
        type,
        n_clicks,
        loading_state,
        setProps,
        ...others
    } = props;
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
            iconPosition={iconPosition}
            loading={loading}
            shape={shape}
            type={type}
            size={size}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdButton>
    );
};

Button.defaultProps = {
    autoInsertSpace: true,
    block: false,
    danger: false,
    disabled: false,
    ghost: false,
    htmlType: "button",
    iconPosition: "start",
    loading: false,
    shape: "default",
    size: "middle",
    type: "default",
    n_clicks: 0,
};

export default Button;
