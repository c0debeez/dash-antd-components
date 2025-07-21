import React, { useCallback } from "react";
import { FloatButton as AntdFloatButton } from "antd";
import { FloatButtonProps } from "props/button";

/**
 * FloatButton
 */
const FloatButton = (props: FloatButtonProps) => {
    const { children, type, shape, n_clicks, loading_state, setProps, ...others } = props;
    const onClick = useCallback(() => {
        setProps({ n_clicks: n_clicks + 1 });
    }, [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <AntdFloatButton
            onClick={onClick}
            type={type}
            shape={shape}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton>
    );
};

FloatButton.defaultProps = {
    type: "default",
    shape: "circle",
    n_clicks: 0,
};

export default FloatButton;
