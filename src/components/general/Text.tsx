import React, { useCallback } from "react";
import { Typography } from "antd";
import { TextProps } from "props/typography";

/**
 * Text
 */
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
    refresh = false,
    loading_state,
    setProps,
    ...others
}: TextProps) => {
    const onClick = useCallback(() => setProps({ n_clicks: n_clicks + 1 }), [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <Typography.Text
            onClick={onClick}
            code={code}
            copyable={copyable}
            delete={isDelete}
            disabled={disabled}
            editable={editable}
            ellipsis={ellipsis}
            mark={mark}
            italic={italic}
            keyboard={keyboard}
            strong={strong}
            type={type}
            underline={underline}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </Typography.Text>
    );
};

export default Text;
