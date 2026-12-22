import AntdFloatButton from "antd/es/float-button";
import React from "react";
import type { TooltipProps } from "antd";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { FloatButtonProps } from "props/general/Button";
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

/** FloatButton */
const FloatButton = ({
    children,
    classNames,
    type = "default",
    shape = "circle",
    style,
    icon,
    content,
    id,
    tooltip,
    href,
    target,
    disabled = false,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    styles,
    ...others
}: FloatButtonProps) => {
    const functionContext = { component: "FloatButton", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdFloatButton
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdFloatButton
    >["styles"];
    const resolvedTooltip =
        tooltip && typeof tooltip === "object" && !Array.isArray(tooltip) && !("namespace" in tooltip)
            ? {
                  ...tooltip,
                  title: renderDashSlot((tooltip as TooltipProps).title as React.ReactNode),
              }
            : renderDashSlot(tooltip as React.ReactNode);
    const debounceWait = resolveDebounceWait(debounce);
    const domProps = omit(DASH_META_PROPS, others);
    const handleLink = useLinks({ href, target, refresh: false, disabled, setProps });
    const { run } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait });
    const onClick = (e: React.MouseEvent) => {
        if (!disabled && typeof setProps === "function") {
            run();
        }
        if (!disabled && href && (!target || target === "_self")) {
            handleLink(e);
        }
    };

    return (
        <AntdFloatButton
            {...({ id } as React.ComponentProps<typeof AntdFloatButton>)}
            onClick={onClick}
            type={type}
            shape={shape}
            href={href}
            target={target}
            disabled={disabled}
            classNames={resolvedClassNames}
            style={style}
            styles={resolvedStyles}
            icon={icon ? renderDashSlot(icon) : icon}
            content={renderDashSlot(content)}
            tooltip={resolvedTooltip}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...domProps}
        >
            {children}
        </AntdFloatButton>
    );
};

export default FloatButton;
