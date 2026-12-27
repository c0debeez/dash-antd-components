import React, { useCallback } from "react";
import { useTypographyEvents } from "hooks/useTypographyEvents";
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
    const { onCopy, onEditableChange, onEditStart, onEditEnd, onEllipsis } = useTypographyEvents({
        setProps,
        n_copy,
        editing,
        ellipsis,
        ellipsisVisible,
    });
    const onClick = useCallback(() => {
        if (!disabled) setProps?.({ n_clicks: n_clicks + 1 });
    }, [disabled, n_clicks, setProps]);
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
