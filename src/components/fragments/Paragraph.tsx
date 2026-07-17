import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { BlockProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
import { normalizeTypographyCopyable, normalizeTypographyEditable, normalizeTypographyEllipsis } from "utils/antd";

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
    setProps,
    loading_state,
    ...others
}: BlockProps) => {
    const onClick = useCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), [n_clicks, setProps]);
    return (
        <Typography.Paragraph
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Paragraph" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(editable, { component: "Paragraph" })}
            ellipsis={normalizeTypographyEllipsis(ellipsis, { component: "Paragraph" })}
            mark={mark}
            italic={italic}
            keyboard={keyboard}
            strong={strong}
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </Typography.Paragraph>
    );
};

export default Paragraph;
