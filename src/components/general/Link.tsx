import React, { useCallback } from "react";
import { Typography } from "antd";
import { LinkProps } from "props/typography";
import { useLink } from "../../utils";

/**
 * Link
 */
const Link = (props: LinkProps) => {
    const {
        children,
        code,
        copyable,
        delete: isDelete,
        disabled,
        editable,
        ellipsis,
        keyboard,
        mark,
        strong,
        italic,
        type,
        underline,
        href,
        target,
        refresh,
        n_clicks,
        loading_state,
        setProps,
        ...others
    } = props;
    const updateLocation = useLink({ href, target, refresh, disabled, setProps });
    const onClick = useCallback(
        (e: React.MouseEvent | React.KeyboardEvent) => {
            if (!disabled && setProps) {
                setProps({ n_clicks: n_clicks + 1 });
                updateLocation(e);
            }
        },
        [n_clicks] // eslint-disable-line react-hooks/exhaustive-deps
    );
    return (
        <Typography.Link
            onClick={onClick}
            code={code}
            copyable={copyable}
            delete={isDelete}
            disabled={disabled}
            editable={editable}
            ellipsis={ellipsis}
            keyboard={keyboard}
            mark={mark}
            strong={strong}
            italic={italic}
            type={type}
            underline={underline}
            href={href}
            target={target}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </Typography.Link>
    );
};

Link.defaultProps = {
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
    refresh: false,
    n_clicks: 0,
};

export default Link;
