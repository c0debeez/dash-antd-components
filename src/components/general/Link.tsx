import React, { useCallback } from "react";
import { Typography } from "antd";
import { LinkProps } from "../../props/typography";
import { useLink } from "../../utils/links";
import { getLoadingState } from "../../utils/dash3";

/** Link */
const Link = ({
    children,
    code = false,
    copyable = false,
    delete: isDelete = false,
    disabled = false,
    editable = false,
    ellipsis = false,
    keyboard = false,
    mark = false,
    strong = false,
    italic = false,
    type,
    underline = false,
    href,
    target,
    refresh = false,
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: LinkProps) => {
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
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </Typography.Link>
    );
};

export default Link;
