import React, { useCallback } from "react";
import { Typography } from "antd";
import { BlockProps } from "props/typography";

/**
 * Paragraph
 */
const Paragraph = (props: BlockProps) => {
    const {
        children,
        code,
        copyable,
        delete: isDelete,
        disabled,
        editable,
        ellipsis,
        mark,
        italic,
        type,
        underline,
        n_clicks,
        loading_state,
        setProps,
        ...others
    } = props;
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
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </Typography.Text>
    );
};

Paragraph.defaultProps = {
    code: false,
    copyable: false,
    delete: false,
    disabled: false,
    editable: false,
    ellipsis: false,
    keyboard: false,
    mark: false,
    strong: false,
    italic: false,
    underline: false,
    n_clicks: 0,
};

export default Paragraph;
