import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { TextProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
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
    editableText,
    keyboard = false,
    strong = false,
    loading_state,
    setProps,
    ...others
}: TextProps) => {
    const onClick = useCallback(() => {
        if (!disabled) setProps?.({ n_clicks: n_clicks + 1 });
    }, [disabled, n_clicks, setProps]);
    const onEditableChange = useCallback(
        (value: string) => {
            setProps?.({ editableText: value });
        },
        [setProps]
    );
    const Component = Typography.Text as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Text" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Text" },
                { text: editableText, onChange: onEditableChange }
            )}
            ellipsis={normalizeTypographyEllipsis(ellipsis, { component: "Text" })}
            mark={mark}
            italic={italic}
            keyboard={keyboard}
            strong={strong}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...resolveAntdProps(others as Record<string, unknown>)}
        >
            {children}
        </Component>
    );
};

export default Text;
