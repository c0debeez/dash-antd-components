import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { BlockProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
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
    editableText,
    ellipsisExpanded,
    setProps,
    loading_state,
    ...others
}: BlockProps) => {
    const onClick = useCallback(() => {
        if (!disabled) setProps?.({ n_clicks: n_clicks + 1 });
    }, [disabled, n_clicks, setProps]);
    const onEditableChange = useCallback(
        (value: string) => {
            setProps?.({ editableText: value });
        },
        [setProps]
    );
    const onEllipsisExpand = useCallback(
        (_event: React.MouseEvent<HTMLElement>, info: { expanded: boolean }) => {
            setProps?.({ ellipsisExpanded: info.expanded });
        },
        [setProps]
    );
    const Component = Typography.Paragraph as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Paragraph" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Paragraph" },
                { text: editableText, onChange: onEditableChange }
            )}
            ellipsis={normalizeTypographyEllipsis(
                ellipsis,
                { component: "Paragraph" },
                { expanded: ellipsisExpanded, onExpand: onEllipsisExpand }
            )}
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

export default Paragraph;
