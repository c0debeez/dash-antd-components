import React from "react";
import AntdButton from "antd/es/button";
import useConfig from "antd/es/config-provider/hooks/useConfig";
import { ButtonProps } from "props/button";
import { getLoadingState } from "utils/dash3";
import { useLinks } from "utils/links";
import { useDebounceFn } from "ahooks";
import { resolveProp } from "utils/funcs";
import { renderDashSlot } from "utils/antd";

/** Button */
const Button = ({
    children,
    id,
    autoInsertSpace,
    block = false,
    classNames,
    danger = false,
    disabled = false,
    ghost = false,
    href,
    target,
    htmlType = "button",
    iconPlacement,
    iconPosition,
    icon,
    loading = false,
    shape,
    size,
    styles,
    type,
    n_clicks = 0,
    debounce = false,
    onClick: jsOnClick,
    loading_state,
    setProps,
    ...others
}: ButtonProps) => {
    const { componentDisabled, componentSize } = useConfig();
    const buttonSize = size ?? componentSize;
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const isDisabled = Boolean(componentDisabled || disabled);
    const mergedIconPlacement = iconPlacement ?? iconPosition;
    const functionContext = { component: "Button", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdButton
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdButton>["styles"];
    const renderedLoading =
        typeof loading === "object" && loading
            ? { ...loading, icon: loading.icon ? renderDashSlot(loading.icon) : loading.icon }
            : loading;

    const { run } = useDebounceFn(
        () => {
            setProps({ n_clicks: n_clicks + 1 });
        },
        { wait: debounceWait, leading: false }
    );

    const onClick = (e: React.MouseEvent) => {
        const nextClicks = n_clicks + 1;
        if (setProps) {
            run();
        }
        if (jsOnClick) {
            try {
                const clickExecutor = resolveProp(jsOnClick, { component: "Button", id });
                if (typeof clickExecutor === "function") {
                    clickExecutor({ id, n_clicks: nextClicks });
                } else {
                    console.error("Button onClick function reference did not resolve to a function.");
                }
            } catch (error) {
                console.error("Failed to execute Button onClick function reference.", error);
            }
        }
        if (!isDisabled && href && (!target || target === "_self")) {
            handleLink(e);
        }
    };
    const handleLink = useLinks({ href, target, refresh: false, disabled: isDisabled, setProps });

    return (
        <AntdButton
            id={id}
            onClick={onClick}
            autoInsertSpace={autoInsertSpace}
            block={block}
            classNames={resolvedClassNames}
            danger={danger}
            disabled={isDisabled}
            ghost={ghost}
            href={href}
            target={target}
            htmlType={htmlType}
            icon={renderDashSlot(icon)}
            iconPlacement={mergedIconPlacement}
            loading={renderedLoading}
            shape={shape}
            styles={resolvedStyles}
            type={type}
            size={buttonSize}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdButton>
    );
};

export default Button;
