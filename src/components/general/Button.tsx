import React, { useState } from "react";
import { Button as AntdButton, ConfigProvider, theme } from "antd";
import { ButtonProps } from "../../props/button";
import { getLoadingState } from "../../utils/dash3";
import { useLinks } from "../../utils/links";
import { useDebounceFn } from "ahooks";
import { parseFuncProps } from "../../utils/funcs";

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
    iconPlacement = "start",
    loading = false,
    shape = "default",
    size = "middle",
    type = "default",
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: ButtonProps) => {
    const { componentDisabled, componentSize } = ConfigProvider.useConfig();
    const { token } = theme.useToken();
    const buttonSize = size ?? componentSize ?? "middle";
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const [isDebouncing, setIsDebouncing] = useState(false);
    const isDisabled = disabled || componentDisabled || isDebouncing;

    const { run: onClick } = useDebounceFn(
        () => {
            setIsDebouncing(false);
        },
        { wait: debounceWait, leading: false, trailing: true }
    );

    const handleButtonClick = (e: React.MouseEvent) => {
        if (debounceWait > 0 && !isDebouncing) {
            setIsDebouncing(true);
            if (!(disabled || componentDisabled) && setProps) {
                setProps({ n_clicks: n_clicks + 1 });
            }
            onClick();
        } else if (debounceWait === 0) {
            if (!(disabled || componentDisabled) && setProps) {
                setProps({ n_clicks: n_clicks + 1 });
            }
        }
        if (!disabled && href && (!target || target === "_self")) {
            handleClick(e);
        }
    };
    const handleClick = useLinks({
        href,
        target,
        refresh: false,
        disabled: isDisabled,
        setProps: href && (!target || target === "_self") ? setProps : undefined,
    });

    const context = {
        token,
        props: {
            type,
            size: buttonSize,
            danger,
            disabled: isDisabled,
            ghost,
            shape,
            block,
            loading,
        },
    };

    return (
        <AntdButton
            onClick={handleButtonClick}
            autoInsertSpace={autoInsertSpace}
            block={block}
            danger={danger}
            disabled={isDisabled}
            ghost={ghost}
            href={href}
            target={target}
            htmlType={htmlType}
            iconPlacement={iconPlacement}
            loading={loading}
            shape={shape}
            type={type}
            size={buttonSize}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...parseFuncProps("Button", others, context)}
        >
            {children}
        </AntdButton>
    );
};

export default Button;
