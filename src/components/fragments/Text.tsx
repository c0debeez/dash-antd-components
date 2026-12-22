import React, { useCallback, useEffect, useRef } from "react";
import Typography from "antd/es/typography";
import { TextProps } from "props/general/Typography";
import { getContextPath, getLoadingState } from "utils/dash3";
import {
    normalizeTypographyCopyable,
    normalizeTypographyEditable,
    normalizeTypographyEllipsis,
    resolveAntdProps,
} from "utils/antd";

/** Text */
const Text = ({
    children,
    code = false,
    copyable = false,
    delete: isDelete = false,
    disabled = false,
    editable = false,
    ellipsis = false,
    mark = false,
    italic = false,
    type,
    underline = false,
    n_clicks = 0,
    n_copy = 0,
    editableText,
    editing,
    ellipsisVisible,
    keyboard = false,
    strong = false,
    loading_state,
    setProps,
    ...others
}: TextProps) => {
    const counters = useRef({ n_copy });
    const nextCount = useCallback((name: keyof typeof counters.current) => {
        counters.current[name] += 1;
        return counters.current[name];
    }, []);
    const editingRef = useRef(editing);
    const ellipsisVisibleRef = useRef(ellipsisVisible);
    useEffect(() => {
        editingRef.current = editing;
    }, [editing]);
    useEffect(() => {
        ellipsisVisibleRef.current = ellipsisVisible;
    }, [ellipsisVisible]);
    useEffect(() => {
        if (ellipsis || !ellipsisVisibleRef.current) return;

        ellipsisVisibleRef.current = false;
        setProps?.({ ellipsisVisible: false });
    }, [ellipsis, setProps]);
    const onClick = useCallback(() => {
        if (!disabled) setProps?.({ n_clicks: n_clicks + 1 });
    }, [disabled, n_clicks, setProps]);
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
    const onEllipsis = useCallback(
        (visible: boolean) => {
            if (ellipsisVisibleRef.current === visible) return;
            ellipsisVisibleRef.current = visible;
            setProps?.({ ellipsisVisible: visible });
        },
        [setProps]
    );
    const componentPath = getContextPath();
    const Component = Typography.Text as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            key={ellipsis ? "ellipsis-enabled" : "ellipsis-disabled"}
            onClickCapture={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Text" }, { onCopy }, componentPath)}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Text" },
                {
                    text: editableText,
                    onChange: onEditableChange,
                    onStart: onEditStart,
                    onCancel: onEditEnd,
                    onEnd: onEditEnd,
                },
                componentPath
            )}
            ellipsis={normalizeTypographyEllipsis(ellipsis, { component: "Text" }, { onEllipsis }, componentPath)}
            mark={mark}
            italic={italic}
            keyboard={keyboard}
            strong={strong}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...resolveAntdProps(others as Record<string, unknown>, componentPath)}
        >
            {children}
        </Component>
    );
};

export default Text;
