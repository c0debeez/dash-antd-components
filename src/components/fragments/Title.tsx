import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { TitleProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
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
    editableText,
    ellipsisExpanded,
    loading_state,
    setProps,
    ...others
}: TitleProps) => {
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
    const Component = Typography.Title as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Title" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(
                editable,
                { component: "Title" },
                { text: editableText, onChange: onEditableChange }
            )}
            ellipsis={normalizeTypographyEllipsis(
                ellipsis,
                { component: "Title" },
                { expanded: ellipsisExpanded, onExpand: onEllipsisExpand }
            )}
            level={level}
            mark={mark}
            italic={italic}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...resolveAntdProps(others as Record<string, unknown>)}
        >
            {children}
        </Component>
    );
};

export default Title;
