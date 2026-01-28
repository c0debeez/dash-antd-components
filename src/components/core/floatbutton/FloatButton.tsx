import { useDebounceFn } from "ahooks";
import { FloatButton as AntdFloatButton } from "antd";
import React from "react";
import { FloatButtonProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";
import { useLinks } from "../../../utils/links";

/** FloatButton */
const FloatButton = ({
    children,
    type = "default",
    shape = "circle",
    href,
    target,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: FloatButtonProps) => {
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run: onClick } = useDebounceFn(
        () => {
            if (setProps) {
                setProps({ n_clicks: n_clicks + 1 });
            }
        },
        {
            wait: debounceWait,
            leading: true,
        }
    );
    const handleClick = useLinks({
        href,
        target,
        refresh: false,
        setProps: href && (!target || target === "_self") ? setProps : undefined,
    });
    const handleButtonClick = (e: React.MouseEvent) => {
        onClick();
        if (href && (!target || target === "_self")) {
            handleClick(e);
        }
    };
    return (
        <AntdFloatButton
            onClick={handleButtonClick}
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
