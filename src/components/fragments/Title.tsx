import React, { useCallback } from "react";
import { useTypographyEvents } from "hooks/useTypographyEvents";
import Typography from "antd/es/typography";
import { TitleProps } from "props/general/Typography";
import { getContextPath, getLoadingState } from "utils/dash3";
import {
    normalizeTypographyCopyable,
    normalizeTypographyEditable,
    normalizeTypographyEllipsis,
    resolveAntdProps,
} from "utils/antd";

/** Title */
const Title = ({
    children,
    code = false,
    copyable = false,
    delete: isDelete = false,
    disabled = false,
    editable = false,
    ellipsis = false,
    level = 1,
    mark = false,
    italic = false,
    type,
    underline = false,
    n_clicks = 0,
    n_copy = 0,
    editableText,
    editing,
    ellipsisVisible,
    ellipsisExpanded,
    loading_state,
    setProps,
    ...others
}: TitleProps) => {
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
    const Component = Typography.Title as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            key={ellipsis ? "ellipsis-enabled" : "ellipsis-disabled"}
            onClickCapture={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Title" }, { onCopy }, componentPath)}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Title" },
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
                { component: "Title" },
                { expanded: ellipsisExpanded, onExpand: onEllipsisExpand, onEllipsis },
                componentPath
            )}
            level={level}
            mark={mark}
            italic={italic}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...resolveAntdProps(others as Record<string, unknown>, componentPath)}
        >
            {children}
        </Component>
    );
};

export default Title;
