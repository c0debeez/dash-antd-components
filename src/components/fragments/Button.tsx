import React from "react";
import AntdButton from "antd/es/button";
import ConfigProvider from "antd/es/config-provider";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { ButtonProps } from "props/general/Button";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useLinks } from "utils/links";
import { omit } from "utils/object";

const DASH_META_PROPS = [
    "key",
    "setProps",
    "loading_state",
    "componentPath",
    "_dashprivate_layout",
    "persistence",
    "persisted_props",
    "persistence_type",
] as const;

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
    icon,
    loading = false,
    shape,
    size,
    styles,
    type,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: ButtonProps) => {
    const { componentDisabled, componentSize } = ConfigProvider.useConfig();
    const buttonSize = size ?? componentSize;
    const debounceWait = resolveDebounceWait(debounce);
    const isDisabled = Boolean(componentDisabled || disabled);
    const functionContext = { component: "Button", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdButton
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdButton>["styles"];
    const renderedLoading =
        typeof loading === "object" && loading
            ? { ...loading, icon: loading.icon ? renderDashSlot(loading.icon) : loading.icon }
            : loading;
    const domProps = omit(DASH_META_PROPS, others);

    const { run } = useDebouncedCallback(
        () => {
            setProps?.({ n_clicks: n_clicks + 1 });
        },
        { wait: debounceWait }
    );

    const handleLink = useLinks({ href, target, refresh: false, disabled: isDisabled, setProps });
    const onClick = (e: React.MouseEvent) => {
        if (!isDisabled && typeof setProps === "function") {
            run();
        }
        if (!isDisabled && href && (!target || target === "_self")) {
            handleLink(e);
        }
    };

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
            iconPlacement={iconPlacement}
            loading={renderedLoading}
            shape={shape}
            styles={resolvedStyles}
            type={type}
            size={buttonSize}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...domProps}
        >
            {children}
        </AntdButton>
    );
};

export default Button;
