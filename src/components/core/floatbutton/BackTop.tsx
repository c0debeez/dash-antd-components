import React, { useCallback } from "react";
import { FloatButton as AntdFloatButton } from "antd";
import { BackTopProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";


/** BackTop */
const BackTop = ({
    children,
    visibilityHeight = 400,
    target,
    duration = 450,
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: BackTopProps) => {
    const onClick = useCallback(() => {
        setProps({ n_clicks: n_clicks + 1 });
    }, [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    return (
        <AntdFloatButton.BackTop
            onClick={onClick}
            visibilityHeight={visibilityHeight}
            target={target ? () => (document.querySelector(target) as HTMLElement) || window : () => window}
            duration={duration}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.BackTop>
    );
};

export default BackTop;
