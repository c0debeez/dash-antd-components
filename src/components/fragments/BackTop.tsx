import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { BackTopProps } from "props/general/Button";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot } from "utils/antd";
import { useDebounceFn } from "ahooks";

/** BackTop */
const BackTop = ({
    children,
    visibilityHeight = 400,
    duration = 450,
    target,
    icon,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: BackTopProps) => {
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait, leading: false });
    const onClick = () => {
        if (setProps) {
            run();
        }
    };
    return (
        <AntdFloatButton.BackTop
            onClick={onClick}
            target={() => (target ? (document.querySelector(target as string) as HTMLElement) : window)}
            visibilityHeight={visibilityHeight}
            duration={duration}
            icon={icon ? renderDashSlot(icon) : icon}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.BackTop>
    );
};

export default BackTop;
