import React, { useCallback } from "react";
import { FloatButton as AntdFloatButton } from "antd";
import { FloatButtonProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";

/** FloatButton */
const FloatButton = ({
    children,
    type = "default",
    shape = "circle",
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: FloatButtonProps) => {
    const onClick = useCallback(() => {
        setProps({ n_clicks: n_clicks + 1 });
    }, [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <AntdFloatButton
            onClick={onClick}
            type={type}
            shape={shape}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton>
    );
};

export default FloatButton;
