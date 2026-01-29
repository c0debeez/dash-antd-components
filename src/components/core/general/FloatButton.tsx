import { FloatButton as AntdFloatButton } from "antd";
import React from "react";
import { FloatButtonProps } from "props/button";
import { getLoadingState } from "utils/dash3";
import { useLinks } from "utils/links";

/** FloatButton */
const FloatButton = ({
    children,
    type = "default",
    shape = "circle",
    href,
    target,
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: FloatButtonProps) => {

    const handleLink = useLinks({ href, target, refresh: false, setProps });
    const onClick = (e: React.MouseEvent) => {
        if (setProps) {
            setProps({ n_clicks: n_clicks + 1 })
        }
        if (href && (!target || target === "_self")) {
            handleLink(e)
        }
    };

    return (
        <AntdFloatButton
            onClick={onClick}
            type={type}
            shape={shape}
            href={href}
            target={target}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton>
    );
};

export default FloatButton;
