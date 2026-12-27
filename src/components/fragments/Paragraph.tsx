import React, { useCallback } from "react";
import { useTypographyEvents } from "hooks/useTypographyEvents";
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
    const { onCopy, onEditableChange, onEditStart, onEditEnd, onEllipsis, onEllipsisExpand } = useTypographyEvents({
        setProps,
        n_copy,
        editing,
        ellipsis,
        ellipsisVisible,
        ellipsisExpanded,
    });
    const onClick = useCallback(() => {
        if (!disabled) setProps?.({ n_clicks: n_clicks + 1 });
    }, [disabled, n_clicks, setProps]);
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
