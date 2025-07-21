import React, { useCallback } from "react";
import { Typography } from "antd";
import { TitleProps } from "props/typography";

/**
 * Title
 */
const Title = (props: TitleProps) => {
    const {
        children,
        code,
        copyable,
        delete: isDelete,
        disabled,
        editable,
        ellipsis,
        level,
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
        <Typography.Title
            onClick={onClick}
            code={code}
            copyable={copyable}
            delete={isDelete}
            disabled={disabled}
            editable={editable}
            ellipsis={ellipsis}
            level={level}
            mark={mark}
            italic={italic}
            type={type}
            underline={underline}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </Typography.Title>
    );
};
Title.defaultProps = {
    code: false,
    copyable: false,
    delete: false,
    disabled: false,
    editable: false,
    ellipsis: false,
    level: 1,
    mark: false,
    italic: false,
    underline: false,
    n_clicks: 0,
};

export default Title;
