import React, { useCallback } from "react";
import Typography from "antd/es/typography";
import { TextProps } from "props/typography";
import { getLoadingState } from "utils/dash3";
import { normalizeTypographyCopyable, normalizeTypographyEditable, normalizeTypographyEllipsis } from "utils/antd";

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
    keyboard = false,
    strong = false,
    loading_state,
    setProps,
    ...others
}: TextProps) => {
    const onClick = useCallback(() => setProps({ n_clicks: n_clicks + 1 }), [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <Typography.Text
            onClick={onClick}
            code={code}
            copyable={normalizeTypographyCopyable(copyable, { component: "Text" })}
            delete={isDelete}
            disabled={disabled}
            editable={normalizeTypographyEditable(editable, { component: "Text" })}
            ellipsis={normalizeTypographyEllipsis(ellipsis, { component: "Text" })}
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
        </Typography.Text>
    );
};

export default Text;
