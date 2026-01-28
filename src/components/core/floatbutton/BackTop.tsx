import { FloatButton as AntdFloatButton } from "antd";
import React from "react";
import { BackTopProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";

/** BackTop */
const BackTop = ({
    children,
    visibilityHeight = 400,
    duration = 450,
    target,
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: BackTopProps) => {
    const onClick = () => {
        setProps({ n_clicks: n_clicks + 1 });
    };
    return (
        <AntdFloatButton.BackTop
            onClick={onClick}
            target={() => (target ? (document.querySelector(target as string) as HTMLElement) : window)}
            visibilityHeight={visibilityHeight}
            duration={duration}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.BackTop>
    );
};

export default BackTop;
