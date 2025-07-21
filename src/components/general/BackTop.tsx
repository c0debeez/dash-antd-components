import React, { useCallback } from "react";
import { FloatButton as AntdFloatButton } from "antd";
import { BackTopProps } from "props/button";

/**
 * BackTop
 */
const BackTop = (props: BackTopProps) => {
    const { children, visibilityHeight, target, duration, n_clicks, loading_state, setProps, ...others } = props;
    const onClick = useCallback(() => {
        setProps({ n_clicks: n_clicks + 1 });
    }, [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <AntdFloatButton.BackTop
            onClick={onClick}
            visibilityHeight={visibilityHeight}
            target={target ? () => (document.querySelector(target) as HTMLElement) || window : () => window}
            duration={duration}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.BackTop>
    );
};

BackTop.defaultProps = {
    duration: 450,
    visibilityHeight: 400,
    n_clicks: 0,
};

export default BackTop;
