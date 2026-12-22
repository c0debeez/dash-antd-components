import React, { useCallback, useEffect, useRef } from "react";
import Typography from "antd/es/typography";
import { BlockProps } from "props/general/Typography";
import { getContextPath, getLoadingState } from "utils/dash3";
import {
    normalizeTypographyCopyable,
    normalizeTypographyEditable,
    normalizeTypographyEllipsis,
    resolveAntdProps,
} from "utils/antd";

/** Paragraph */
const Paragraph = ({
    children,
    code = false,
    copyable = false,
    delete: isDelete = false,
    disabled = false,
    editable = false,
    ellipsis = false,
    mark = false,
    italic = false,
    keyboard = false,
    strong = false,
    type,
    underline = false,
    n_clicks = 0,
    n_copy = 0,
    editableText,
    editing,
    ellipsisVisible,
    ellipsisExpanded,
    setProps,
    loading_state,
    ...others
}: BlockProps) => {
    const counters = useRef({ n_copy });
    const nextCount = useCallback((name: keyof typeof counters.current) => {
        counters.current[name] += 1;
        return counters.current[name];
    }, []);
    const editingRef = useRef(editing);
    const ellipsisVisibleRef = useRef(ellipsisVisible);
    const ellipsisExpandedRef = useRef(ellipsisExpanded);
    useEffect(() => {
        editingRef.current = editing;
    }, [editing]);
    useEffect(() => {
        ellipsisVisibleRef.current = ellipsisVisible;
    }, [ellipsisVisible]);
    useEffect(() => {
        ellipsisExpandedRef.current = ellipsisExpanded;
    }, [ellipsisExpanded]);
    useEffect(() => {
        if (ellipsis) return;

        const resetState: { ellipsisVisible?: false; ellipsisExpanded?: false } = {};
        if (ellipsisVisibleRef.current) {
            ellipsisVisibleRef.current = false;
            resetState.ellipsisVisible = false;
        }
        if (ellipsisExpandedRef.current) {
            ellipsisExpandedRef.current = false;
            resetState.ellipsisExpanded = false;
        }
        if (Object.keys(resetState).length > 0) setProps?.(resetState);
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
    const onEllipsisExpand = useCallback(
        (_event: React.MouseEvent<HTMLElement>, info: { expanded: boolean }) => {
            if (ellipsisExpandedRef.current === info.expanded) return;
            ellipsisExpandedRef.current = info.expanded;
            setProps?.({ ellipsisExpanded: info.expanded });
        },
        [setProps]
    );
    const onEllipsis = useCallback(
        (visible: boolean) => {
            if (ellipsisVisibleRef.current === visible) return;
            ellipsisVisibleRef.current = visible;
            setProps?.({ ellipsisVisible: visible });
        },
        [setProps]
    );
    const componentPath = getContextPath();
    const Component = Typography.Paragraph as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            key={ellipsis ? "ellipsis-enabled" : "ellipsis-disabled"}
            onClickCapture={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Paragraph" }, { onCopy }, componentPath)}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Paragraph" },
                {
                    text: editableText,
                    onChange: onEditableChange,
                    onStart: onEditStart,
                    onCancel: onEditEnd,
                    onEnd: onEditEnd,
                },
                componentPath
            )}
            ellipsis={normalizeTypographyEllipsis(
                ellipsis,
                { component: "Paragraph" },
                { expanded: ellipsisExpanded, onExpand: onEllipsisExpand, onEllipsis },
                componentPath
            )}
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

export default Paragraph;
