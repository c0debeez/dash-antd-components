import { CloseOutlined } from "@ant-design/icons";
import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { FloatButtonGroupProps } from "props/button";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot } from "utils/antd";

/** FloatButtonGroup */
const FloatButtonGroup = ({
    children,
    shape = "circle",
    open,
    closeIcon = <CloseOutlined />,
    placement = "top",
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: FloatButtonGroupProps) => {
    const onClick = () => {
        setProps?.({ n_clicks: n_clicks + 1 });
    };
    const onOpenChange = (open: boolean) => {
        setProps?.({ open: open });
    };

    return (
        <AntdFloatButton.Group
            onClick={onClick}
            shape={shape}
            open={open}
            closeIcon={renderDashSlot(closeIcon)}
            placement={placement}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {renderDashSlot(children)}
        </AntdFloatButton.Group>
    );
};

export default FloatButtonGroup;
