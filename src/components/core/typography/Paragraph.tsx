import React, { useCallback } from "react";
import { Typography } from "antd";
import { BlockProps } from "../../../props/typography";
import { getLoadingState } from "../../../utils/dash3";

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
            type={type}
            underline={underline}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            keyboard={keyboard}
            strong={strong}
            {children}
        </Typography.Text>
    );
};

export default Paragraph;
