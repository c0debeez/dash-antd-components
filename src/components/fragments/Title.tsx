import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { TitleProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
import { normalizeTypographyCopyable, normalizeTypographyEditable, normalizeTypographyEllipsis } from "utils/antd";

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
    loading_state,
    setProps,
    ...others
}: TitleProps) => {
    const onClick = useCallback(() => setProps({ n_clicks: n_clicks + 1 }), [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <Typography.Title
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Title" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(editable, { component: "Title" })}
            ellipsis={normalizeTypographyEllipsis(ellipsis, { component: "Title" })}
            level={level}
            mark={mark}
            italic={italic}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </Typography.Title>
    );
};

export default Title;
