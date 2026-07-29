import { CloseOutlined } from "@ant-design/icons";
import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { FloatButtonGroupProps } from "props/button";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot } from "utils/antd";
import { useDebounceFn } from "ahooks";

/** FloatButtonGroup */
const FloatButtonGroup = ({
    children,
    shape = "circle",
    open,
    closeIcon = <CloseOutlined />,
    placement = "top",
    trigger,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: FloatButtonGroupProps) => {
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait, leading: false });
    const onClick = () => {
        run();
    };
    const onOpenChange = (open: boolean) => {
        setProps?.({ open: open });
    };
    const menuProps = trigger ? { trigger, open, onOpenChange } : {};

    return (
        <AntdFloatButton.Group
            onClick={onClick}
            shape={shape}
            closeIcon={renderDashSlot(closeIcon)}
            placement={placement}
            {...menuProps}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {renderDashSlot(children)}
        </AntdFloatButton.Group>
    );
};

export default FloatButtonGroup;
