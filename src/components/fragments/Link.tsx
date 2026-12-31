import React, { useCallback } from "react";
import { useTypographyEvents } from "hooks/useTypographyEvents";
import Typography from "antd/es/typography";
import { LinkProps } from "props/general/Typography";
import { useLinks } from "utils/links";
import { getContextPath, getLoadingState } from "utils/dash3";
import { normalizeTypographyCopyable, normalizeTypographyEditable, resolveAntdProps } from "utils/antd";

/** Link */
const Link = ({
    children,
    code = false,
    copyable = false,
    delete: isDelete = false,
    disabled = false,
    editable = false,
    ellipsis = false,
    keyboard = false,
    mark = false,
    strong = false,
    italic = false,
    type,
    underline = false,
    href,
    target,
    refresh = false,
    n_clicks = 0,
    n_copy = 0,
    editableText,
    editing,
    loading_state,
    setProps,
    ...others
}: LinkProps) => {
    const { onCopy, onEditableChange, onEditStart, onEditEnd } = useTypographyEvents({ setProps, n_copy, editing });
    const componentPath = getContextPath();
    const Component = Typography.Link as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const shouldUseLinkNavigation = href && (!target || target === "_self");
    const handleLinkClick = useLinks({
        href,
        target,
        refresh,
        disabled,
        setProps: shouldUseLinkNavigation ? setProps : undefined,
    });

    const onClick = useCallback(
        (e: React.MouseEvent | React.KeyboardEvent) => {
            if (!disabled && !e.defaultPrevented) {
                setProps?.({ n_clicks: n_clicks + 1 });
                if (shouldUseLinkNavigation) {
                    handleLinkClick(e);
                }
            }
        },
        [n_clicks, setProps, disabled, shouldUseLinkNavigation, handleLinkClick]
    );
    return (
        <Component
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Link" }, { onCopy }, componentPath)}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Link" },
                {
                    text: editableText,
                    onChange: onEditableChange,
                    onStart: onEditStart,
                    onCancel: onEditEnd,
                    onEnd: onEditEnd,
                },
                componentPath
            )}
            ellipsis={ellipsis}
            keyboard={keyboard}
            mark={mark}
            strong={strong}
            italic={italic}
            type={type}
            underline={underline}
            href={href}
            target={target}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...resolveAntdProps(others as Record<string, unknown>, componentPath)}
        >
            {children}
        </Component>
    );
};

export default Link;
