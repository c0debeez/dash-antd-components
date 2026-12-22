import React, { useCallback, useEffect, useRef } from "react";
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
    const counters = useRef({ n_copy });
    const nextCount = useCallback((name: keyof typeof counters.current) => {
        counters.current[name] += 1;
        return counters.current[name];
    }, []);
    const editingRef = useRef(editing);
    useEffect(() => {
        editingRef.current = editing;
    }, [editing]);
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
            if (!disabled) {
                setProps?.({ n_clicks: n_clicks + 1 });
                if (shouldUseLinkNavigation) {
                    handleLinkClick(e);
                }
            }
        },
        [n_clicks, setProps, disabled, shouldUseLinkNavigation, handleLinkClick]
    );
    const onEditableChange = useCallback(
        (value: string) => {
            editingRef.current = false;
            setProps?.({ editableText: value, editing: false });
        },
        [setProps]
    );
    const onCopy = useCallback(() => setProps?.({ n_copy: nextCount("n_copy") }), [nextCount, setProps]);
    const setEditing = useCallback(
        (value: boolean) => {
            if (editingRef.current === value) return;
            editingRef.current = value;
            setProps?.({ editing: value });
        },
        [setProps]
    );
    const onEditStart = useCallback(() => setEditing(true), [setEditing]);
    const onEditEnd = useCallback(() => setEditing(false), [setEditing]);
    return (
        <Component
            onClickCapture={onClick}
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
