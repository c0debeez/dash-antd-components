import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { FloatButtonProps } from "props/button";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { useLinks } from "utils/links";
import { useDebounceFn } from "ahooks";

/** FloatButton */
const FloatButton = ({
    children,
    type = "default",
    shape = "circle",
    style,
    icon,
    content,
    description,
    tooltip,
    href,
    target,
    disabled = false,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: FloatButtonProps) => {
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const handleLink = useLinks({ href, target, refresh: false, disabled, setProps });
    const { run } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait, leading: false });
    const onClick = (e: React.MouseEvent) => {
        if (!disabled && setProps) {
            run();
        }
        if (!disabled && href && (!target || target === "_self")) {
            handleLink(e);
        }
    };

    return (
        <AntdFloatButton
            onClick={onClick}
            type={type}
            shape={shape}
            href={href}
            target={target}
            disabled={disabled}
            style={style}
            icon={icon ? renderDashSlot(icon) : icon}
            content={renderDashSlot(content ?? description)}
            tooltip={renderDashSlot(tooltip)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton>
    );
};

export default FloatButton;
